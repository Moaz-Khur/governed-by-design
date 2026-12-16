"""
LLM gateway: one place where every model call goes through.
Reference: Implementation & Operations, IMP-6 (LLM Integration Patterns), IMP-16 (Observability)

Uses LiteLLM's acompletion as a provider-neutral client. Model ids use
LiteLLM's "provider/model" form, e.g. "openai/<model>" or
"anthropic/<model>"; pick ids from your provider's current model list and
keep them in configuration (DEFAULT_MODEL, FALLBACK_MODELS).

The completion function is injectable so tests run offline with a fake.
"""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

import structlog
from prometheus_client import Counter, Histogram
from tenacity import AsyncRetrying, retry_if_exception, stop_after_attempt, wait_exponential

from observability.genai_tracing import inference_span, record_usage

log = structlog.get_logger()

LLM_REQUESTS = Counter("llm_requests_total", "LLM requests", ["model", "provider", "status"])
LLM_LATENCY = Histogram("llm_request_duration_seconds", "LLM request duration", ["model", "provider"])
LLM_TOKENS = Counter("llm_tokens_total", "Tokens used", ["model", "type"])

CompletionFn = Callable[..., Awaitable[Any]]


def _is_transient(exc: BaseException) -> bool:
    """Retry rate limits, timeouts and provider outages; never bad requests."""
    try:
        from litellm.exceptions import APIConnectionError, RateLimitError, ServiceUnavailableError, Timeout
    except ImportError:
        return isinstance(exc, (TimeoutError, ConnectionError))
    return isinstance(exc, (RateLimitError, APIConnectionError, ServiceUnavailableError, Timeout, TimeoutError))


def provider_of(model: str) -> str:
    """Provider name from a LiteLLM 'provider/model' id (defaults to 'openai')."""
    return model.split("/", 1)[0] if "/" in model else "openai"


@dataclass
class LLMConfig:
    default_model: str = field(default_factory=lambda: os.getenv("DEFAULT_MODEL", ""))
    fallback_models: list[str] = field(
        default_factory=lambda: [m for m in os.getenv("FALLBACK_MODELS", "").split(",") if m]
    )
    timeout: float = 30.0
    max_attempts: int = 3
    cache_ttl_seconds: int = 0  # 0 disables the response cache


class LLMGateway:
    def __init__(
        self,
        config: LLMConfig | None = None,
        completion_fn: CompletionFn | None = None,
        cache: Any | None = None,
    ):
        """
        Args:
            config: gateway settings.
            completion_fn: async callable with LiteLLM's acompletion signature.
                Defaults to litellm.acompletion (imported lazily).
            cache: optional async cache with get(key) and set(key, value, ex=ttl),
                e.g. redis.asyncio.Redis. Only deterministic calls should be cached.
        """
        self.config = config or LLMConfig()
        self._completion_fn = completion_fn
        self.cache = cache

    @property
    def completion_fn(self) -> CompletionFn:
        if self._completion_fn is None:
            import litellm

            self._completion_fn = litellm.acompletion
        return self._completion_fn

    def _resolve(self, model: str | None) -> str:
        model = model or self.config.default_model
        if not model:
            raise ValueError("No model given and DEFAULT_MODEL is not set")
        return model

    @staticmethod
    def _messages(prompt: str, system_prompt: str | None) -> list[dict[str, str]]:
        messages = [{"role": "system", "content": system_prompt}] if system_prompt else []
        messages.append({"role": "user", "content": prompt})
        return messages

    @staticmethod
    def _cache_key(model: str, messages: list[dict], **params: Any) -> str:
        blob = json.dumps({"model": model, "messages": messages, **params}, sort_keys=True)
        return "llm:" + hashlib.sha256(blob.encode()).hexdigest()

    async def complete(
        self,
        prompt: str,
        model: str | None = None,
        max_tokens: int = 500,
        temperature: float = 0.0,
        system_prompt: str | None = None,
    ) -> dict[str, Any]:
        model = self._resolve(model)
        provider = provider_of(model)
        messages = self._messages(prompt, system_prompt)

        use_cache = self.cache is not None and self.config.cache_ttl_seconds > 0 and temperature == 0
        key = self._cache_key(model, messages, max_tokens=max_tokens) if use_cache else ""
        if use_cache and (hit := await self.cache.get(key)):
            return json.loads(hit)

        with inference_span(provider, model, max_tokens=max_tokens, temperature=temperature) as span, \
                LLM_LATENCY.labels(model=model, provider=provider).time():
            try:
                async for attempt in AsyncRetrying(
                    stop=stop_after_attempt(self.config.max_attempts),
                    wait=wait_exponential(multiplier=1, min=1, max=10),
                    retry=retry_if_exception(_is_transient),
                    reraise=True,
                ):
                    with attempt:
                        response = await self.completion_fn(
                            model=model,
                            messages=messages,
                            max_tokens=max_tokens,
                            temperature=temperature,
                            timeout=self.config.timeout,
                        )
            except Exception:
                LLM_REQUESTS.labels(model=model, provider=provider, status="error").inc()
                raise

            choice = response.choices[0]
            usage = getattr(response, "usage", None)
            in_tok = getattr(usage, "prompt_tokens", 0) or 0
            out_tok = getattr(usage, "completion_tokens", 0) or 0
            record_usage(span, getattr(response, "model", model), in_tok, out_tok, choice.finish_reason)

        LLM_REQUESTS.labels(model=model, provider=provider, status="success").inc()
        LLM_TOKENS.labels(model=model, type="input").inc(in_tok)
        LLM_TOKENS.labels(model=model, type="output").inc(out_tok)
        result = {
            "content": choice.message.content or "",
            "model": getattr(response, "model", model),
            "prompt_tokens": in_tok,
            "completion_tokens": out_tok,
            "finish_reason": choice.finish_reason or "unknown",
        }
        if use_cache:
            await self.cache.set(key, json.dumps(result), ex=self.config.cache_ttl_seconds)
        return result

    async def complete_with_fallback(self, prompt: str, models: list[str] | None = None, **kwargs: Any) -> dict:
        """Try the default model, then each fallback. Raises the last error if all fail."""
        candidates = models or self.configured_models()
        last_error: Exception | None = None
        for model in candidates:
            try:
                return await self.complete(prompt, model=model, **kwargs)
            except Exception as exc:  # noqa: BLE001
                log.warning("model_failed", model=model, error_type=type(exc).__name__)
                last_error = exc
        raise last_error or RuntimeError("no models configured")

    async def stream(
        self,
        prompt: str,
        model: str | None = None,
        max_tokens: int = 500,
        temperature: float = 0.0,
        system_prompt: str | None = None,
    ) -> AsyncIterator[str]:
        """Yield text chunks. Output checks (IMP-8) must run on the assembled text before release."""
        model = self._resolve(model)
        response = await self.completion_fn(
            model=model,
            messages=self._messages(prompt, system_prompt),
            max_tokens=max_tokens,
            temperature=temperature,
            stream=True,
            timeout=self.config.timeout,
        )
        async for chunk in response:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    def configured_models(self) -> list[str]:
        return [m for m in (self.config.default_model, *self.config.fallback_models) if m]
