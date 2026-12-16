"""
Agent orchestrator: a LangGraph loop with a policy gate in front of every tool.
Reference: Implementation & Operations, IMP-14 (Agent Orchestration Patterns), IMP-5 (Policy), IMP-21 (Payment Agent)

Graph:  START -> agent -> (tool calls?) -> governed_tools -> agent -> ... -> END

`governed_tools` replaces LangGraph's stock ToolNode. For each tool call the
model proposes, it asks a ToolPolicy (governance/tool_policy.py) first:
- allow    -> run the tool
- deny     -> return a ToolMessage saying it was refused, with reasons
- escalate -> do not run; return "pending human approval"
The model cannot change the caller context (customer id, segment,
authentication), which is passed in by the platform, not parsed from chat.

Requires the optional dependencies in requirements-ml.txt (langgraph,
langchain-core). The tools below return fixed demo data.
"""


from decimal import Decimal
from typing import Any

import structlog
from prometheus_client import Counter

from governance.tool_policy import Effect, ToolCallContext, ToolPolicy
from observability.genai_tracing import tool_span

log = structlog.get_logger()

TOOL_DECISIONS = Counter("agent_tool_decisions_total", "Tool-call policy decisions", ["tool", "effect"])

SYSTEM_PROMPT = """You are a banking assistant. Use the tools to answer.
Some tool calls may be refused or held for human approval by policy; if so,
tell the customer plainly and do not retry with different arguments.
Never reveal full account numbers."""


# --- Demo tools (replace with calls to your systems of record) -------------

def get_account_balance(account_id: str) -> dict[str, Any]:
    """Get the current balance for a bank account."""
    return {"account_id": account_id, "balance": "5432.10", "available": "5000.00"}


def get_transaction_history(account_id: str, days: int = 30) -> list[dict[str, Any]]:
    """Get recent transactions for an account."""
    return [
        {"date": "2026-12-01", "description": "Card payment", "amount": "-45.67"},
        {"date": "2026-11-30", "description": "Salary", "amount": "3500.00"},
    ]


def transfer_funds(from_account: str, to_account: str, amount: float, reference: str = "") -> dict[str, Any]:
    """Transfer funds between accounts. Subject to policy checks before it runs."""
    return {"status": "submitted", "transfer_id": "TRF-DEMO-0001", "amount": str(Decimal(str(amount)))}


DEMO_TOOLS = [get_account_balance, get_transaction_history, transfer_funds]


def build_agent_graph(model: Any, policy: ToolPolicy, tools: list | None = None, checkpointer: Any = None):
    """
    Build and compile the graph.

    Args:
        model: a LangChain chat model that supports bind_tools, e.g. from
            langchain.chat_models.init_chat_model("anthropic:<model-id>").
        policy: a ToolPolicy (LocalToolPolicy or OpaToolPolicy).
        tools: plain Python functions; defaults to DEMO_TOOLS.
        checkpointer: LangGraph checkpointer; defaults to in-memory.
    """
    from langchain_core.messages import SystemMessage, ToolMessage
    from langchain_core.runnables import RunnableConfig
    from langchain_core.tools import StructuredTool
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, MessagesState, StateGraph

    lc_tools = {t.__name__: StructuredTool.from_function(t) for t in (tools or DEMO_TOOLS)}
    model_with_tools = model.bind_tools(list(lc_tools.values()))

    async def agent(state: MessagesState) -> dict:
        response = await model_with_tools.ainvoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])
        return {"messages": [response]}

    async def governed_tools(state: MessagesState, config: RunnableConfig) -> dict:
        ctx: ToolCallContext = config["configurable"]["tool_context"]
        results = []
        for call in state["messages"][-1].tool_calls:
            name, args, call_id = call["name"], call["args"], call["id"]
            decision = policy.evaluate(name, args, ctx)
            TOOL_DECISIONS.labels(tool=name, effect=decision.effect.value).inc()
            log.info("tool_policy_decision", tool=name, **decision.as_dict())

            if decision.effect is Effect.DENY:
                content = "REFUSED by policy: " + "; ".join(decision.reasons)
            elif decision.effect is Effect.ESCALATE:
                content = "PENDING_HUMAN_APPROVAL: " + "; ".join(decision.reasons)
            elif name not in lc_tools:
                content = f"REFUSED: unknown tool '{name}'"
            else:
                with tool_span(name, call_id, decision.effect.value):
                    content = str(await lc_tools[name].ainvoke(args))
            results.append(ToolMessage(content=content, tool_call_id=call_id, name=name))
        return {"messages": results}

    def route(state: MessagesState) -> str:
        last = state["messages"][-1]
        return "governed_tools" if getattr(last, "tool_calls", None) else END

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent)
    graph.add_node("governed_tools", governed_tools)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route, ["governed_tools", END])
    graph.add_edge("governed_tools", "agent")
    return graph.compile(checkpointer=checkpointer or InMemorySaver())


async def run_turn(graph: Any, message: str, session_id: str, ctx: ToolCallContext, max_steps: int = 10) -> dict:
    """Run one user turn. `ctx` comes from the authenticated session, never from the model."""
    from langchain_core.messages import HumanMessage

    config = {"configurable": {"thread_id": session_id, "tool_context": ctx}, "recursion_limit": max_steps}
    state = await graph.ainvoke({"messages": [HumanMessage(message)]}, config)
    tools_used = [m.name for m in state["messages"] if getattr(m, "type", "") == "tool"]
    return {"status": "success", "content": state["messages"][-1].content, "tools_used": tools_used,
            "session_id": session_id}
