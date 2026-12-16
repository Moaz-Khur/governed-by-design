"""
OpenTelemetry spans for LLM calls and tool executions.
Reference: Implementation & Operations, IMP-16 (Observability Implementation)

Attribute names follow the OpenTelemetry GenAI semantic conventions, which
moved to https://github.com/open-telemetry/semantic-conventions-genai
(v0.1.0, status: Development). Development conventions can still change:
pin the version you follow and keep names in this one module.

Prompt and completion text are NOT recorded. In a bank they usually contain
personal data; record them only into a store with the right retention and
access controls (IMP-9).
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.trace import Span, SpanKind, Status, StatusCode

SEMCONV_VERSION = "semantic-conventions-genai v0.1.0"

tracer = trace.get_tracer("governed_by_design.implementation")


@contextmanager
def inference_span(
    provider: str,
    model: str,
    operation: str = "chat",
    max_tokens: int | None = None,
    temperature: float | None = None,
) -> Iterator[Span]:
    """Span for one model call. Name: '{operation} {model}', kind CLIENT."""
    with tracer.start_as_current_span(f"{operation} {model}", kind=SpanKind.CLIENT) as span:
        span.set_attribute("gen_ai.operation.name", operation)
        span.set_attribute("gen_ai.provider.name", provider)
        span.set_attribute("gen_ai.request.model", model)
        if max_tokens is not None:
            span.set_attribute("gen_ai.request.max_tokens", max_tokens)
        if temperature is not None:
            span.set_attribute("gen_ai.request.temperature", temperature)
        try:
            yield span
        except Exception as exc:
            span.set_attribute("error.type", type(exc).__qualname__)
            span.set_status(Status(StatusCode.ERROR))
            raise


def record_usage(
    span: Span,
    response_model: str | None,
    input_tokens: int | None,
    output_tokens: int | None,
    finish_reason: str | None,
) -> None:
    if response_model:
        span.set_attribute("gen_ai.response.model", response_model)
    if input_tokens is not None:
        span.set_attribute("gen_ai.usage.input_tokens", input_tokens)
    if output_tokens is not None:
        span.set_attribute("gen_ai.usage.output_tokens", output_tokens)
    if finish_reason:
        span.set_attribute("gen_ai.response.finish_reasons", [finish_reason])


@contextmanager
def tool_span(tool_name: str, call_id: str | None = None, policy_effect: str | None = None) -> Iterator[Span]:
    """Span for a tool execution. Name: 'execute_tool {tool_name}'."""
    with tracer.start_as_current_span(f"execute_tool {tool_name}", kind=SpanKind.INTERNAL) as span:
        span.set_attribute("gen_ai.operation.name", "execute_tool")
        span.set_attribute("gen_ai.tool.name", tool_name)
        if call_id:
            span.set_attribute("gen_ai.tool.call.id", call_id)
        if policy_effect:
            # Not a semantic-convention attribute: our own namespace.
            span.set_attribute("bank.policy.effect", policy_effect)
        try:
            yield span
        except Exception as exc:
            span.set_attribute("error.type", type(exc).__qualname__)
            span.set_status(Status(StatusCode.ERROR))
            raise
