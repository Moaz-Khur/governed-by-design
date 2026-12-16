from types import SimpleNamespace

import pytest

from agents.llm_gateway import LLMConfig, LLMGateway, provider_of


def response(content="ok", model="m"):
    return SimpleNamespace(
        model=model,
        choices=[SimpleNamespace(message=SimpleNamespace(content=content), finish_reason="stop")],
        usage=SimpleNamespace(prompt_tokens=3, completion_tokens=1),
    )


def test_provider_from_model_id():
    assert provider_of("anthropic/some-model") == "anthropic"
    assert provider_of("bare-model") == "openai"


async def test_requires_a_model():
    gw = LLMGateway(LLMConfig(default_model=""), completion_fn=None)
    with pytest.raises(ValueError):
        await gw.complete("hi")


async def test_fallback_to_second_model():
    calls = []

    async def flaky(**kw):
        calls.append(kw["model"])
        if kw["model"] == "primary/m":
            raise RuntimeError("provider down")
        return response(model=kw["model"])

    gw = LLMGateway(LLMConfig(default_model="primary/m", fallback_models=["backup/m"], max_attempts=1),
                    completion_fn=flaky)
    result = await gw.complete_with_fallback("hi")
    assert result["model"] == "backup/m"
    assert calls == ["primary/m", "backup/m"]


async def test_cache_used_for_deterministic_calls():
    class DictCache(dict):
        async def get(self, k):
            return super().get(k)

        async def set(self, k, v, ex=None):
            self[k] = v

    count = 0

    async def fn(**kw):
        nonlocal count
        count += 1
        return response()

    gw = LLMGateway(LLMConfig(default_model="x/m", cache_ttl_seconds=60), completion_fn=fn, cache=DictCache())
    await gw.complete("same", temperature=0)
    await gw.complete("same", temperature=0)
    assert count == 1
