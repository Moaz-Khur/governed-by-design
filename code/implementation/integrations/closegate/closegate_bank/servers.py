"""
MCP servers for the IMP-21 payment agent and the IMP-22 KYC agent, with
closegate's gate in front of every tool.
Reference: Implementation & Operations, IMP-11 (MCP), IMP-21, IMP-22

Uses the MCP Python SDK v2 (MCPServer), as python/mcp_server/banking_server.py
does. The tool names and shapes follow that server and the chapters.

Identity comes from the transport, as in closegate: GBD_ACTOR_ID for stdio
(set by the process that launches the server), e.g. "llm:payment-agent" or
"human:ops-alice". No tool takes an actor argument, so a model cannot claim
to be a person. Over Streamable HTTP a deployment must bind the actor to the
caller's authentication (OAuth); that is not shown here.

    GBD_ACTOR_ID=llm:payment-agent python -m closegate_bank.servers payments
    GBD_ACTOR_ID=llm:kyc-agent     python -m closegate_bank.servers kyc

Demo only: the customer context and records are fixed.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Callable
from typing import Literal

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from governance.jurisdiction import load_jurisdiction
from governance.tool_policy import ToolCallContext

from .audit import AuditLog
from .gate import Application, BankGate, ScreeningAlert, Store, tier_of
from .policy import load_bank_policy

ActorProvider = Callable[[], str]

# Stand-in for the authenticated customer session (as in banking_server.py).
DEMO_CONTEXT = ToolCallContext(
    customer_id="C-DEMO-1",
    customer_segment="premium",  # 25,000 single-payment limit in the UK example
    authenticated=True,
    known_payees=frozenset({"ACC-SAVINGS-1"}),
)


def env_actor(default: str) -> ActorProvider:
    return lambda: os.environ.get("GBD_ACTOR_ID", default)


def demo_store() -> Store:
    return Store(
        account_markers={"ACC-POA-1": frozenset({"POWER-OF-ATTORNEY"})},
        international_payees=frozenset({"DE89370400440532013000"}),
        applications={
            "APP-1001": Application("APP-1001", "C-DEMO-1", "Documents requested", True,
                                    ("Proof of address",)),
            "APP-2002": Application("APP-2002", "C-OTHER-9", "Under review", True),
            "APP-3003": Application("APP-3003", "C-DEMO-1", "Closed", False, checks_complete=True),
        },
        alerts={
            "ALT-1": ScreeningAlert("ALT-1", "C-DEMO-1", "SANCTIONS"),
            "ALT-2": ScreeningAlert("ALT-2", "C-DEMO-1", "ADVERSE-MEDIA"),
        },
    )


def demo_gate(audit_path: str = ":memory:") -> BankGate:
    profile = load_jurisdiction()
    policy = load_bank_policy(profile)
    audit = AuditLog(audit_path, policy_id=policy.policy_id, policy_sha256=policy.sha256)
    return BankGate(profile, policy, audit, demo_store())


def _meta(tool: str, read_only: bool = False, destructive: bool = False) -> dict:
    return {
        "meta": {"tier": tier_of(tool).value},
        "annotations": ToolAnnotations(read_only_hint=read_only, destructive_hint=destructive),
    }


def payment_server(gate: BankGate, actor: ActorProvider | None = None) -> MCPServer:
    """IMP-21 payment tools. Money moves only after closegate's gate releases it."""
    actor = actor or env_actor("llm:payment-agent")
    mcp = MCPServer("governed-payments-closegate")
    currency = gate.profile.currency

    @mcp.tool(**_meta("get_account_balance", read_only=True))
    def get_account_balance(account_id: str) -> dict:
        """Get the current balance for one of the customer's accounts."""
        gate.audit.record(actor_id=actor(), event_type="DATA_ACCESS", tool="get_account_balance",
                          tier=tier_of("get_account_balance").value, subject_id=account_id)
        return {"account_id": account_id, "balance": "5432.10", "currency": currency}

    @mcp.tool(**_meta("get_transaction_history", read_only=True))
    def get_transaction_history(account_id: str, days: int = 30) -> dict:
        """List recent transactions for one of the customer's accounts."""
        gate.audit.record(actor_id=actor(), event_type="DATA_ACCESS", tool="get_transaction_history",
                          tier=tier_of("get_transaction_history").value, subject_id=account_id)
        return {"account_id": account_id, "days": days, "transactions": [
            {"date": "2026-12-01", "description": "Card payment", "amount": "-45.67"}]}

    @mcp.tool(**_meta("initiate_transfer"))
    def initiate_transfer(from_account: str, to_account: str, amount: str, reference: str = "") -> dict:
        """Propose a transfer. The payment is released only if the policy gate allows it;
        otherwise it is held for a person or refused, and the reply quotes the rule."""
        return gate.propose_payment(actor(), DEMO_CONTEXT, from_account, to_account, amount)

    @mcp.tool(**_meta("approve_payment", destructive=True))
    def approve_payment(payment_id: str, rationale: str = "") -> dict:
        """Approve a held payment. Only a person other than the proposer can do this;
        approvals above the human-review threshold need a rationale."""
        return gate.approve_payment(actor(), payment_id, rationale or None)

    return mcp


def kyc_server(gate: BankGate, actor: ActorProvider | None = None) -> MCPServer:
    """IMP-22 KYC tools: customer-safe answers only; screening decisions stay with people."""
    actor = actor or env_actor("llm:kyc-agent")
    mcp = MCPServer("governed-kyc-closegate")

    @mcp.tool(**_meta("check_application_status", read_only=True))
    def check_application_status(application_id: str) -> dict:
        """Check the status of the customer's own KYC application."""
        return gate.application_status(actor(), DEMO_CONTEXT, application_id)

    @mcp.tool(**_meta("check_compliance_status", read_only=True))
    def check_compliance_status(application_id: str) -> dict:
        """Say whether checks are complete or in progress. Never gives details."""
        return gate.compliance_status(actor(), DEMO_CONTEXT, application_id)

    @mcp.tool(**_meta("create_upload_session"))
    def create_upload_session(application_id: str, document_type: str) -> dict:
        """Create a secure upload session. Documents are never accepted in chat."""
        return gate.upload_session(actor(), DEMO_CONTEXT, application_id, document_type)

    @mcp.tool(**_meta("disposition_screening_alert", destructive=True))
    def disposition_screening_alert(alert_id: str, disposition: Literal["true_match", "false_positive"],
                                    rationale: str = "") -> dict:
        """Analyst tool: confirm or discount a screening alert. Sanctions and PEP alerts
        are a person's decision; a customer-facing deployment does not register this tool."""
        return gate.disposition_alert(actor(), alert_id, disposition, rationale or None)

    return mcp


def main(argv: list[str]) -> None:
    which = argv[1] if len(argv) > 1 else "payments"
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    gate = demo_gate(os.environ.get("GBD_AUDIT_DB", ":memory:"))
    server = payment_server(gate) if which == "payments" else kyc_server(gate)
    if transport == "streamable-http":
        server.run("streamable-http", host=os.environ.get("MCP_HOST", "127.0.0.1"),
                   port=int(os.environ.get("MCP_PORT", "8090")))
    else:
        server.run()


if __name__ == "__main__":
    main(sys.argv)
