"""
MCP server exposing banking tools behind the same policy gate as the agent.
Reference: Implementation & Operations, IMP-11 (MCP Integration)

Uses the official MCP Python SDK v2 (`mcp` 2.x), where the high-level server
class is MCPServer (it was FastMCP in SDK 1.x).

    python -m mcp_server.banking_server           # stdio transport
    mcp dev mcp_server/banking_server.py          # MCP Inspector (needs mcp[cli])

Demo only: the customer context is fixed. In a real deployment the caller's
identity comes from the transport's authentication (OAuth for Streamable
HTTP), never from tool arguments the model fills in.
"""

from __future__ import annotations

from decimal import Decimal

from mcp.server import MCPServer

from governance.jurisdiction import load_jurisdiction
from governance.tool_policy import Effect, LocalToolPolicy, ToolCallContext

profile = load_jurisdiction()
policy = LocalToolPolicy(profile)

mcp = MCPServer("governed-banking-demo")

# Stand-in for the authenticated session.
DEMO_CONTEXT = ToolCallContext(
    customer_id="C-DEMO-1",
    customer_segment="retail",
    authenticated=True,
    known_payees=frozenset({"ACC-SAVINGS-1"}),
)


@mcp.tool()
def get_account_balance(account_id: str) -> dict:
    """Get the current balance for one of the customer's accounts."""
    decision = policy.evaluate("get_account_balance", {"account_id": account_id}, DEMO_CONTEXT)
    if not decision.allowed:
        return {"status": "refused", "reasons": list(decision.reasons)}
    return {"account_id": account_id, "balance": "5432.10", "currency": profile.currency}


@mcp.tool()
def get_transaction_history(account_id: str, days: int = 30) -> dict:
    """List recent transactions for one of the customer's accounts."""
    decision = policy.evaluate("get_transaction_history", {"account_id": account_id}, DEMO_CONTEXT)
    if not decision.allowed:
        return {"status": "refused", "reasons": list(decision.reasons)}
    return {"account_id": account_id, "days": days, "transactions": [
        {"date": "2026-12-01", "description": "Card payment", "amount": "-45.67"},
    ]}


@mcp.tool()
def initiate_transfer(from_account: str, to_account: str, amount: float, reference: str = "") -> dict:
    """Start a transfer. Large or unusual transfers are held for human approval."""
    args = {"from_account": from_account, "to_account": to_account, "amount": amount}
    decision = policy.evaluate("initiate_transfer", args, DEMO_CONTEXT)
    if decision.effect is Effect.DENY:
        return {"status": "refused", "reasons": list(decision.reasons)}
    if decision.effect is Effect.ESCALATE:
        return {"status": "pending_approval", "reasons": list(decision.reasons),
                "obligations": list(decision.obligations)}
    return {"status": "submitted", "amount": str(Decimal(str(amount))), "currency": profile.currency,
            "obligations": list(decision.obligations)}


@mcp.resource("customer://{customer_id}/profile")
def customer_profile(customer_id: str) -> str:
    """Minimal profile. Only the authenticated customer's own profile is served."""
    if customer_id != DEMO_CONTEXT.customer_id:
        raise PermissionError("not your profile")
    return f'{{"customer_id": "{customer_id}", "segment": "{DEMO_CONTEXT.customer_segment}"}}'


if __name__ == "__main__":
    mcp.run()
