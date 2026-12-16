"""Policy gate inside the LangGraph loop. Skipped unless requirements-ml.txt is installed."""

import pytest

pytest.importorskip("langgraph")

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel  # noqa: E402
from langchain_core.messages import AIMessage  # noqa: E402

from agents.orchestrator import build_agent_graph, run_turn  # noqa: E402
from governance.tool_policy import LocalToolPolicy, ToolCallContext  # noqa: E402


class FakeToolModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def scripted(amount):
    call = {"name": "transfer_funds", "id": "call-1",
            "args": {"from_account": "A", "to_account": "ACC-KNOWN", "amount": amount}}
    return FakeToolModel(responses=[AIMessage(content="", tool_calls=[call]), AIMessage(content="Done.")])


def ctx(segment="business"):
    return ToolCallContext("C-1", segment, authenticated=True, known_payees=frozenset({"ACC-KNOWN"}))


async def tool_result(uk, amount, segment="business"):
    graph = build_agent_graph(scripted(amount), LocalToolPolicy(uk))
    await run_turn(graph, "pay", "s-1", ctx(segment))
    state = await graph.aget_state({"configurable": {"thread_id": "s-1"}})
    return [m for m in state.values["messages"] if m.type == "tool"][0].content


async def test_allowed_transfer_runs_tool(uk):
    assert "submitted" in await tool_result(uk, 100)


async def test_large_transfer_held_for_human(uk):
    assert (await tool_result(uk, 20000)).startswith("PENDING_HUMAN_APPROVAL")


async def test_over_limit_transfer_refused(uk):
    assert (await tool_result(uk, 9000, segment="retail")).startswith("REFUSED")
