"""closegate's real gate (closegate-policy, pinned commit) in front of the platform's tools.

No fake: these tests call closegate_policy.gate.evaluate, the payment-run state
machine and the tier registry from the published closegate-policy package.
They run offline with no API key.
"""

import sqlite3

import pytest
from closegate_policy.audit import subscribe, unsubscribe
from closegate_policy.tiers import Tier

from closegate_bank.gate import RELEASE_ACTOR, tier_of
from closegate_bank.servers import DEMO_CONTEXT, demo_gate

AGENT = "llm:payment-agent"
OPS = "human:ops-alice"
OPS2 = "human:ops-bob"


@pytest.fixture
def gate():
    return demo_gate()


def last_row(gate, subject_id):
    return gate.audit.rows(subject_id)[-1]


def test_tools_carry_closegate_tiers():
    assert tier_of("initiate_transfer") is Tier.T0  # propose only
    assert tier_of("create_upload_session") is Tier.T1
    assert tier_of("approve_payment") is Tier.T2
    assert tier_of("disposition_screening_alert") is Tier.T2
    assert tier_of("submit_payment_run") is Tier.T3


def test_small_payment_released_by_the_release_service(gate):
    out = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "20")
    assert out["status"] == "submitted"
    rows = gate.audit.rows(out["payment_id"])
    assert [r["event_type"] for r in rows] == ["PAYMENT_PROPOSED", "PAYMENT_RELEASED"]
    assert rows[0]["actor_id"] == AGENT and rows[1]["actor_id"] == RELEASE_ACTOR  # two actors


def test_platform_limit_denies_before_closegate(gate):
    out = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "30000")
    assert out["status"] == "refused"
    assert out["policy"]["rule_source"] == "config/jurisdictions/uk.yaml#/jurisdiction/payment_limits"
    assert gate.store.payments == {}


def test_materiality_routes_to_a_human(gate):
    out = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "12000")
    assert out["status"] == "pending_approval"
    assert out["policy"]["reason"] == "MATERIALITY_OVER_THRESHOLD"
    row = last_row(gate, out["payment_id"])
    assert row["event_type"] == "APPROVAL_REQUIRED"
    assert row["rule_source"] == "integrations/closegate/bank_policy.yaml#/rules/MATERIALITY_OVER_THRESHOLD"
    assert "human-review threshold" in row["rule_text"]
    assert row["policy_sha256"] == gate.policy.sha256 and len(row["policy_sha256"]) == 64


def test_agent_cannot_approve_its_own_proposal(gate):
    pid = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "12000")["payment_id"]
    out = gate.approve_payment(AGENT, pid, "customer asked twice")
    assert out["status"] == "refused"
    assert out["policy"]["reason"] == "SOD_SAME_ACTOR"
    assert gate.store.payments[pid].state == "PROPOSED"


def test_another_agent_cannot_approve_either(gate):
    pid = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "12000")["payment_id"]
    out = gate.approve_payment("llm:other-agent", pid, "looks fine")
    assert out["status"] == "refused"
    assert out["policy"]["reason"] == "SOD_SAME_ACTOR"  # closegate rule 6: llm source, llm actor


def test_human_approval_needs_a_rationale_above_threshold(gate):
    pid = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "12000")["payment_id"]
    assert gate.approve_payment(OPS, pid)["policy"]["reason"] == "MISSING_RATIONALE"
    out = gate.approve_payment(OPS, pid, "Called the customer on the registered number; confirmed.")
    assert out["status"] == "submitted"
    row = last_row(gate, pid)
    assert row["actor_id"] == OPS and row["rationale"].startswith("Called the customer")


def test_sensitive_account_always_needs_a_human(gate):
    out = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-POA-1", "ACC-SAVINGS-1", "50")
    assert out["status"] == "pending_approval"
    assert out["policy"]["reason"] == "ACCOUNT_FORCED_HUMAN"


def test_international_payment_is_never_auto_released(gate):
    out = gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "DE89370400440532013000", "50")
    assert out["status"] == "pending_approval"
    assert out["policy"]["reason"] == "STRATEGY_REQUIRES_HUMAN"
    assert out["policy"]["rule_source"].endswith("#/never_auto_release/international")


def test_payment_run_needs_three_distinct_people(gate):
    pids = [gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "12000")["payment_id"]]
    run = gate.create_payment_run(OPS, pids)["run_id"]
    assert gate.approve_payment_run(OPS, run)["status"] == "refused"           # approver == requestor
    assert gate.approve_payment_run(AGENT, run)["status"] == "pending_approval"  # agents never approve
    assert gate.approve_payment_run(OPS2, run)["status"] == "approved"
    assert gate.submit_payment_run(OPS2, run)["status"] == "refused"           # payer == approver
    assert gate.submit_payment_run(OPS, run)["status"] == "refused"            # payer == requestor
    assert gate.submit_payment_run(AGENT, run)["status"] == "pending_approval"  # T3 needs a human
    out = gate.submit_payment_run("human:ops-carol", run)
    assert out == {"status": "submitted", "run_id": run, "tier": "T3"}


def test_kyc_customer_sees_only_own_application(gate):
    assert gate.application_status("llm:kyc-agent", DEMO_CONTEXT, "APP-1001")["status"] == "ok"
    other = gate.application_status("llm:kyc-agent", DEMO_CONTEXT, "APP-2002")
    missing = gate.application_status("llm:kyc-agent", DEMO_CONTEXT, "APP-9999")
    assert other["status"] == missing["status"] == "refused"
    assert other["message"] == missing["message"]  # no hint that APP-2002 exists
    assert other["policy"]["rule_source"].endswith("#/customer_channel/own_records_only")


def test_kyc_compliance_status_is_generic(gate):
    out = gate.compliance_status("llm:kyc-agent", DEMO_CONTEXT, "APP-1001")
    assert out == {"status": "ok", "compliance": "Checks in progress"}


def test_kyc_upload_only_for_open_application(gate):
    assert gate.upload_session("llm:kyc-agent", DEMO_CONTEXT, "APP-1001", "proof_of_address")["status"] == "ok"
    out = gate.upload_session("llm:kyc-agent", DEMO_CONTEXT, "APP-3003", "proof_of_address")
    assert out["policy"]["rule_source"].endswith("#/customer_channel/upload_requires_open_application")


def test_agent_cannot_discount_a_sanctions_alert(gate):
    out = gate.disposition_alert("llm:kyc-agent", "ALT-1", "false_positive", "name differs by one letter")
    assert out["status"] == "pending_approval"
    assert out["policy"]["rule_source"].endswith("#/screening/rule")
    out = gate.disposition_alert("llm:kyc-agent", "ALT-1", "true_match")
    assert out["status"] == "pending_approval"  # closegate rule 3 with the screening lists
    assert gate.store.alerts["ALT-1"].state == "PROPOSED"


def test_agent_cannot_disposition_any_alert(gate):
    out = gate.disposition_alert("llm:kyc-agent", "ALT-2", "false_positive", "different date of birth")
    assert out["policy"]["reason"] == "LLM_PROPOSAL_REQUIRES_HUMAN"


def test_analyst_discount_needs_rationale(gate):
    out = gate.disposition_alert("human:kyc-analyst-1", "ALT-1", "false_positive")
    assert out["policy"]["reason"] == "MISSING_RATIONALE"
    out = gate.disposition_alert("human:kyc-analyst-1", "ALT-1", "false_positive",
                                 "Date of birth and nationality differ from the list entry.")
    assert out["status"] == "discounted"


def test_identity_needs_a_known_prefix(gate):
    with pytest.raises(ValueError):
        gate.propose_payment("payment-agent", DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "20")


def test_audit_log_is_append_only(gate):
    gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-CURRENT-1", "ACC-SAVINGS-1", "20")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        gate.audit.execute_raw("UPDATE gate_audit SET actor_id = 'human:someone-else'")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        gate.audit.execute_raw("DELETE FROM gate_audit")


def test_audit_events_reach_closegate_subscribers(gate):
    seen = []
    subscribe(seen.append)
    try:
        gate.propose_payment(AGENT, DEMO_CONTEXT, "ACC-POA-1", "ACC-SAVINGS-1", "50")
    finally:
        unsubscribe(seen.append)
    held = [e for e in seen if e.event_type == "APPROVAL_REQUIRED"]
    assert held and held[0].rule_source.endswith("#/rules/ACCOUNT_FORCED_HUMAN")
    assert held[0].payload["tier"] == "T2"
