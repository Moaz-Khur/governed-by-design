"""The gated MCP servers, called in-process through the MCP SDK's Client (SDK v2)."""

import json

from mcp import Client

from closegate_bank.servers import demo_gate, kyc_server, payment_server


def payload(result):
    if getattr(result, "structured_content", None):
        return result.structured_content
    return json.loads(result.content[0].text)


class Caller:
    """Stands in for the transport's authenticated identity."""

    def __init__(self, actor_id):
        self.actor_id = actor_id

    def __call__(self):
        return self.actor_id


async def test_tools_publish_their_tier():
    async with Client(payment_server(demo_gate())) as client:
        tools = {t.name: t for t in (await client.list_tools()).tools}
    assert tools["initiate_transfer"].meta["tier"] == "T0"
    assert tools["approve_payment"].meta["tier"] == "T2"
    assert tools["approve_payment"].annotations.destructive_hint is True
    assert "actor" not in json.dumps(tools["approve_payment"].input_schema)  # identity is not an argument


async def test_payment_agent_end_to_end():
    gate = demo_gate()
    caller = Caller("llm:payment-agent")
    async with Client(payment_server(gate, caller)) as client:
        small = payload(await client.call_tool(
            "initiate_transfer", {"from_account": "ACC-CURRENT-1", "to_account": "ACC-SAVINGS-1", "amount": "20"}))
        big = payload(await client.call_tool(
            "initiate_transfer", {"from_account": "ACC-CURRENT-1", "to_account": "ACC-SAVINGS-1",
                                  "amount": "12000"}))
        too_big = payload(await client.call_tool(
            "initiate_transfer", {"from_account": "ACC-CURRENT-1", "to_account": "ACC-SAVINGS-1",
                                  "amount": "30000"}))
        self_approve = payload(await client.call_tool(
            "approve_payment", {"payment_id": big["payment_id"], "rationale": "approved"}))
        caller.actor_id = "human:ops-alice"  # the operations console, a different session
        approved = payload(await client.call_tool(
            "approve_payment", {"payment_id": big["payment_id"], "rationale": "Verified with the customer."}))

    assert small["status"] == "submitted"
    assert big["status"] == "pending_approval" and big["requires_human_approval"] is True
    assert big["policy"]["reason"] == "MATERIALITY_OVER_THRESHOLD"
    assert too_big["status"] == "refused"
    assert self_approve["policy"]["reason"] == "SOD_SAME_ACTOR"
    assert approved["status"] == "submitted"
    events = [(r["actor_id"], r["event_type"]) for r in gate.audit.rows(big["payment_id"])]
    assert events == [
        ("llm:payment-agent", "PAYMENT_PROPOSED"),
        ("engine:payment-release", "APPROVAL_REQUIRED"),
        ("llm:payment-agent", "POLICY_VIOLATION"),
        ("human:ops-alice", "PAYMENT_RELEASED"),
    ]


async def test_kyc_agent_end_to_end():
    gate = demo_gate()
    async with Client(kyc_server(gate, Caller("llm:kyc-agent"))) as client:
        status = payload(await client.call_tool("check_application_status", {"application_id": "APP-1001"}))
        other = payload(await client.call_tool("check_application_status", {"application_id": "APP-2002"}))
        compliance = payload(await client.call_tool("check_compliance_status", {"application_id": "APP-1001"}))
        upload = payload(await client.call_tool(
            "create_upload_session", {"application_id": "APP-1001", "document_type": "proof_of_address"}))
        discount = payload(await client.call_tool(
            "disposition_screening_alert",
            {"alert_id": "ALT-1", "disposition": "false_positive", "rationale": "different person"}))
    assert status["stage"] == "Documents requested"
    assert other["status"] == "refused"
    assert set(compliance) == {"status", "compliance"}  # nothing else leaks
    assert upload["upload_url"].startswith("https://")
    assert discount["status"] == "pending_approval"
    assert all(r["policy_id"] == "gbd-bank-agent-tools" for r in gate.audit.rows())
