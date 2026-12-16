"""
closegate's policy gate in front of the companion platform's payment and KYC tools.
Reference: Implementation & Operations, IMP-5 (Policy Enforcement), IMP-11 (MCP),
IMP-21 (Payment Agent), IMP-22 (KYC Agent); Governance & Risk, GOV-9 (controls)

Two gates run, in this order, on every money-moving call:

1. The platform's own deterministic policy (governance.tool_policy.LocalToolPolicy,
   or OPA in production): authentication, the tool allow-list and the
   per-segment payment limits from the jurisdiction profile. A deny here is
   final.
2. closegate's gate (closegate_policy.gate.evaluate), in closegate's own terms:
   the agent PROPOSEs a payment; a different actor CONFIRMs it. The gate
   enforces segregation of duties (proposer != confirmer), materiality
   (the release service may not confirm above the threshold), always-human
   accounts and never-auto-release payment types, and a recorded rationale
   for above-threshold approvals.

Tools carry closegate tiers (closegate_policy.tiers): T0 read or propose,
T1 reversible, T2 needs a human above materiality or on sensitive accounts,
T3 irreversible and needs two distinct humans.

Identity comes from the transport (see servers.py), never from a tool
argument, so an agent cannot claim to be a person.

Every decision writes one audit row that quotes the rule that made it.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any

from closegate_policy.clauses import PolicyClause, PolicyReason
from closegate_policy.fsm.base import TransitionError
from closegate_policy.fsm.payment_run import APPROVED, DRAFT, PAYMENT_RUN_FSM
from closegate_policy.gate import (
    Action,
    ActorContext,
    Allow,
    Decision,
    Deny,
    MatchContext,
    RequireHumanApproval,
    evaluate,
)
from closegate_policy.identity import Actor, actor_from_id
from closegate_policy.tiers import Tier, get_tool_info, register_tool

from governance.jurisdiction import JurisdictionProfile
from governance.tool_policy import Effect, LocalToolPolicy, ToolCallContext

from .audit import AuditLog
from .policy import BankPolicy

# closegate's gate only confirms records in this state (gate.py, rule 1).
_GATE_OPEN_STATE = "PROPOSED_MATCH"

PROPOSED = "PROPOSED"
RELEASED = "SUBMITTED"
REFUSED = "REFUSED"
CONFIRMED = "CONFIRMED"
DISCOUNTED = "DISCOUNTED"

# ---------------------------------------------------------------------------
# Tool tiers, registered the way closegate's engine registers its own tools.
# ---------------------------------------------------------------------------

TOOL_TIERS: dict[str, tuple[Tier, str]] = {
    # IMP-21 payment agent
    "get_account_balance": (Tier.T0, "Read a balance."),
    "get_transaction_history": (Tier.T0, "Read recent transactions."),
    "initiate_transfer": (Tier.T0, "Propose a payment; release is a separate, gated step."),
    "approve_payment": (Tier.T2, "Approve a proposed payment. SoD, materiality and rationale apply."),
    "create_payment_run": (Tier.T1, "Draft a business payment run from proposed payments."),
    "approve_payment_run": (Tier.T2, "Approve a business payment run. Approver differs from requestor."),
    "submit_payment_run": (Tier.T3, "Submit an approved payment run. Two distinct humans."),
    # IMP-22 KYC agent
    "check_application_status": (Tier.T0, "Customer-safe application status."),
    "check_compliance_status": (Tier.T0, "Generic compliance status, no details."),
    "create_upload_session": (Tier.T1, "Create a secure upload session; it expires."),
    "disposition_screening_alert": (Tier.T2, "Confirm or discount a screening alert."),
}

# The release service: deterministic code that tries to release each proposal.
RELEASE_ACTOR = "engine:payment-release"


def _register_tiers() -> None:
    for name, (tier, description) in TOOL_TIERS.items():
        def tag() -> None:  # registration is by function name, as in closegate
            """Tier tag."""
        tag.__name__ = name
        register_tool(tier=tier, description=description)(tag)


_register_tiers()


def tier_of(tool: str) -> Tier:
    return get_tool_info(tool).tier


# ---------------------------------------------------------------------------
# Records
# ---------------------------------------------------------------------------


@dataclass
class Payment:
    id: str
    customer_id: str
    from_account: str
    to_account: str
    amount: Decimal
    currency: str
    payment_type: str  # "domestic" | "international"
    account_markers: frozenset[str]
    proposed_by: str
    source: str  # actor kind of the proposer: "llm" | "human" | "engine"
    state: str = PROPOSED
    obligations: tuple[str, ...] = ()


@dataclass
class ScreeningAlert:
    id: str
    customer_id: str
    list_name: str  # "SANCTIONS" | "PEP" | "ADVERSE-MEDIA" ...
    proposed_by: str = "engine:screening"
    state: str = PROPOSED


@dataclass
class PaymentRun:
    id: str
    payment_ids: tuple[str, ...]
    requestor: str
    state: str = DRAFT
    approver: str | None = None
    payer: str | None = None


@dataclass
class Application:
    id: str
    applicant_id: str
    stage: str
    in_progress: bool
    pending_items: tuple[str, ...] = ()
    checks_complete: bool = False


@dataclass
class Store:
    """In-memory records for the demo. A bank uses its own systems of record."""

    payments: dict[str, Payment] = field(default_factory=dict)
    alerts: dict[str, ScreeningAlert] = field(default_factory=dict)
    runs: dict[str, PaymentRun] = field(default_factory=dict)
    applications: dict[str, Application] = field(default_factory=dict)
    account_markers: dict[str, frozenset[str]] = field(default_factory=dict)
    international_payees: frozenset[str] = frozenset()


def _amount(value: Any) -> Decimal | None:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        return None


def _ctx_for(actor: Actor) -> ActorContext:
    return ActorContext(id=actor.id, kind=actor.kind.value)


# ---------------------------------------------------------------------------
# The gate
# ---------------------------------------------------------------------------


class BankGate:
    def __init__(self, profile: JurisdictionProfile, policy: BankPolicy, audit: AuditLog,
                 store: Store | None = None, platform_policy: Any = None):
        self.profile = profile
        self.policy = policy
        self.audit = audit
        self.store = store or Store()
        self.platform_policy = platform_policy or LocalToolPolicy(profile)
        self._ids = itertools.count(1)

    # -- helpers ------------------------------------------------------------

    def _next(self, prefix: str) -> str:
        return f"{prefix}-{next(self._ids):04d}"

    def _platform_citation(self, reasons: tuple[str, ...]) -> dict[str, str]:
        text = "; ".join(reasons) or "denied by platform policy"
        pointer = "#/jurisdiction/payment_limits" if "limit" in text else ""
        source = (f"config/jurisdictions/{self.profile.id}.yaml{pointer}" if pointer
                  else "python/governance/tool_policy.py#LocalToolPolicy")
        return {"reason": "PLATFORM_POLICY", "rule_text": text, "rule_source": source}

    def _no_agent_above_t1(self, tool: str, actor: Actor, decision: Decision) -> Decision:
        """Defence in depth for T2/T3: an agent never takes the human decision.

        closegate's gate routes above-materiality confirmations to a human
        only for engine actors today (closegate issue #2), and its REJECT
        branch checks only the rationale. closegate's own AP workflow adds the
        same check for llm actors on T2/T3 tools; this mirrors it.
        """
        if isinstance(decision, Allow) and actor.is_llm and tier_of(tool) in (Tier.T2, Tier.T3):
            return RequireHumanApproval(self.policy.config.clauses[PolicyReason.LLM_PROPOSAL_REQUIRES_HUMAN])
        return decision

    def _payment_match(self, p: Payment) -> MatchContext:
        return MatchContext(
            match_id=p.id,
            state=_GATE_OPEN_STATE if p.state == PROPOSED else p.state,
            proposed_by=p.proposed_by,
            source=p.source,
            match_type=p.payment_type,
            amount_usd=p.amount,  # closegate's field name; the amount is in p.currency
        )

    @staticmethod
    def _envelope(decision: Decision) -> dict[str, Any]:
        if isinstance(decision, Allow):
            return {}
        return {"policy": decision.clause.to_payload()}

    # -- IMP-21: payments ---------------------------------------------------

    def propose_payment(self, actor_id: str, ctx: ToolCallContext, from_account: str,
                        to_account: str, amount: Any) -> dict[str, Any]:
        """initiate_transfer: platform limits, then closegate PROPOSE, then a release attempt."""
        tool = "initiate_transfer"
        actor = actor_from_id(actor_id)
        args = {"from_account": from_account, "to_account": to_account, "amount": amount}

        platform = self.platform_policy.evaluate(tool, args, ctx)
        if platform.effect is Effect.DENY:
            cite = self._platform_citation(platform.reasons)
            self.audit.record(actor_id=actor.id, event_type="POLICY_VIOLATION", tool=tool,
                              tier=tier_of(tool).value, clause=cite, payload=args)
            return {"status": "refused", "policy": cite}

        value = _amount(amount)
        markers = self.store.account_markers.get(from_account, frozenset())
        payment = Payment(
            id=self._next("PAY"), customer_id=ctx.customer_id, from_account=from_account,
            to_account=to_account, amount=value, currency=self.profile.currency,
            payment_type="international" if to_account in self.store.international_payees else "domestic",
            account_markers=markers, proposed_by=actor.id, source=actor.kind.value,
            obligations=tuple(platform.obligations),
        )
        # PROPOSE always passes closegate's gate; it is still called, so there is one write path.
        evaluate(action=Action.PROPOSE, match=self._payment_match(payment), actor=_ctx_for(actor),
                 match_account_codes=markers, rationale=None, config=self.policy.config)
        self.store.payments[payment.id] = payment
        self.audit.record(actor_id=actor.id, event_type="PAYMENT_PROPOSED", tool=tool,
                          tier=tier_of(tool).value, subject_id=payment.id, after_state=PROPOSED,
                          payload={**args, "payment_type": payment.payment_type,
                                   "obligations": list(payment.obligations)})
        return self._confirm(payment, actor_from_id(RELEASE_ACTOR), "approve_payment", rationale=None)

    def approve_payment(self, actor_id: str, payment_id: str, rationale: str | None = None) -> dict[str, Any]:
        """approve_payment (T2): a CONFIRM by whoever the transport says is calling."""
        payment = self.store.payments.get(payment_id)
        actor = actor_from_id(actor_id)
        if payment is None:
            clause = self.policy.config.clauses[PolicyReason.STATE_INVALID]
            self.audit.record(actor_id=actor.id, event_type="POLICY_VIOLATION", tool="approve_payment",
                              tier=tier_of("approve_payment").value, subject_id=payment_id, clause=clause)
            return {"status": "refused", "payment_id": payment_id, "policy": clause.to_payload()}
        return self._confirm(payment, actor, "approve_payment", rationale)

    def _confirm(self, payment: Payment, actor: Actor, tool: str, rationale: str | None) -> dict[str, Any]:
        decision = evaluate(action=Action.CONFIRM, match=self._payment_match(payment), actor=_ctx_for(actor),
                            match_account_codes=payment.account_markers, rationale=rationale,
                            config=self.policy.config)
        decision = self._no_agent_above_t1(tool, actor, decision)
        before = payment.state
        base = {"payment_id": payment.id, "amount": str(payment.amount), "currency": payment.currency,
                "obligations": list(payment.obligations)}
        if isinstance(decision, Allow):
            payment.state = RELEASED
            self.audit.record(actor_id=actor.id, event_type="PAYMENT_RELEASED", tool=tool,
                              tier=tier_of(tool).value, subject_id=payment.id, before_state=before,
                              after_state=RELEASED, rationale=rationale)
            return {"status": "submitted", **base}
        clause = decision.clause
        event = "APPROVAL_REQUIRED" if isinstance(decision, RequireHumanApproval) else "POLICY_VIOLATION"
        self.audit.record(actor_id=actor.id, event_type=event, tool=tool, tier=tier_of(tool).value,
                          subject_id=payment.id, before_state=before, after_state=payment.state,
                          clause=clause, rationale=rationale)
        status = "pending_approval" if isinstance(decision, RequireHumanApproval) else "refused"
        return {"status": status, "requires_human_approval": status == "pending_approval",
                **base, **self._envelope(decision)}

    # -- Business payment runs: closegate's payment-run state machine -------

    def create_payment_run(self, actor_id: str, payment_ids: list[str]) -> dict[str, Any]:
        actor = actor_from_id(actor_id)
        run = PaymentRun(id=self._next("RUN"), payment_ids=tuple(payment_ids), requestor=actor.id)
        self.store.runs[run.id] = run
        self.audit.record(actor_id=actor.id, event_type="PAYMENT_RUN_DRAFTED", tool="create_payment_run",
                          tier=tier_of("create_payment_run").value, subject_id=run.id, after_state=DRAFT,
                          payload={"payment_ids": list(payment_ids)})
        return {"status": "draft", "run_id": run.id}

    def _run_transition(self, tool: str, actor_id: str, run_id: str, name: str, from_state: str,
                        previous: str | None) -> dict[str, Any]:
        actor = actor_from_id(actor_id)
        run = self.store.runs.get(run_id)
        if run is None or run.state != from_state:
            clause = self.policy.config.clauses[PolicyReason.STATE_INVALID]
            self.audit.record(actor_id=actor.id, event_type="POLICY_VIOLATION", tool=tool,
                              tier=tier_of(tool).value, subject_id=run_id, clause=clause)
            return {"status": "refused", "run_id": run_id, "policy": clause.to_payload()}
        transition = PAYMENT_RUN_FSM.find(run.state, name)

        def fsm_clause(reason: PolicyReason) -> PolicyClause:
            # The state machine's own description is the rule text.
            return PolicyClause(reason=reason, rule_text=transition.description or name,
                                rule_source=f"closegate_policy.fsm.payment_run#/transitions/{name}")

        detail = None
        decision: Decision = Allow()
        try:
            PAYMENT_RUN_FSM.transition(from_state=run.state, name=name, actor_id=actor.id,
                                       actor_kind=actor.kind.value, previous_actor_id=previous)
        except TransitionError as exc:
            detail = str(exc)
            decision = (RequireHumanApproval(fsm_clause(PolicyReason.LLM_PROPOSAL_REQUIRES_HUMAN))
                        if "requires a human" in detail else Deny(fsm_clause(PolicyReason.SOD_SAME_ACTOR)))
        # The FSM compares the payer with the approver only; its description
        # also requires payer != requestor, so that is checked here.
        if isinstance(decision, Allow) and name == "submit" and actor.id == run.requestor:
            decision, detail = Deny(fsm_clause(PolicyReason.SOD_SAME_ACTOR)), "payer is the requestor"
        decision = self._no_agent_above_t1(tool, actor, decision)

        before = run.state
        if isinstance(decision, Allow):
            run.state = transition.to_state
            if name == "approve":
                run.approver = actor.id
            else:
                run.payer = actor.id
            self.audit.record(actor_id=actor.id, event_type=f"PAYMENT_RUN_{name.upper()}", tool=tool,
                              tier=transition.tier.value, subject_id=run.id, before_state=before,
                              after_state=run.state)
            return {"status": run.state.lower(), "run_id": run.id, "tier": transition.tier.value}
        pending = isinstance(decision, RequireHumanApproval)
        self.audit.record(actor_id=actor.id, event_type="APPROVAL_REQUIRED" if pending else "POLICY_VIOLATION",
                          tool=tool, tier=transition.tier.value, subject_id=run.id, before_state=before,
                          after_state=before, clause=decision.clause, payload={"detail": detail})
        return {"status": "pending_approval" if pending else "refused", "run_id": run.id,
                "tier": transition.tier.value, **self._envelope(decision)}

    def approve_payment_run(self, actor_id: str, run_id: str) -> dict[str, Any]:
        """DRAFT -> APPROVED (T2): approver must differ from the requestor."""
        run = self.store.runs.get(run_id)
        return self._run_transition("approve_payment_run", actor_id, run_id, "approve", DRAFT,
                                    run.requestor if run else None)

    def submit_payment_run(self, actor_id: str, run_id: str) -> dict[str, Any]:
        """APPROVED -> SUBMITTED (T3): a human, distinct from the approver and the requestor."""
        run = self.store.runs.get(run_id)
        return self._run_transition("submit_payment_run", actor_id, run_id, "submit", APPROVED,
                                    run.approver if run else None)

    # -- IMP-22: KYC --------------------------------------------------------

    def _own_application(self, tool: str, actor: Actor, ctx: ToolCallContext,
                         application_id: str) -> tuple[Application | None, dict[str, Any] | None]:
        app = self.store.applications.get(application_id)
        if app is None or app.applicant_id != ctx.customer_id:
            cite = self.policy.channel_rules["own_records_only"]
            self.audit.record(actor_id=actor.id, event_type="POLICY_VIOLATION", tool=tool,
                              tier=tier_of(tool).value, subject_id=application_id, clause=cite)
            # Same answer whether the application exists or not.
            return None, {"status": "refused", "message": "No application found for this reference.",
                          "policy": cite}
        return app, None

    def application_status(self, actor_id: str, ctx: ToolCallContext, application_id: str) -> dict[str, Any]:
        tool = "check_application_status"
        actor = actor_from_id(actor_id)
        app, refused = self._own_application(tool, actor, ctx, application_id)
        if refused:
            return refused
        self.audit.record(actor_id=actor.id, event_type="DATA_ACCESS", tool=tool, tier=tier_of(tool).value,
                          subject_id=app.id)
        return {"status": "ok", "stage": app.stage, "pending_items": list(app.pending_items)}

    def compliance_status(self, actor_id: str, ctx: ToolCallContext, application_id: str) -> dict[str, Any]:
        tool = "check_compliance_status"
        actor = actor_from_id(actor_id)
        app, refused = self._own_application(tool, actor, ctx, application_id)
        if refused:
            return refused
        self.audit.record(actor_id=actor.id, event_type="DATA_ACCESS", tool=tool, tier=tier_of(tool).value,
                          subject_id=app.id)
        # Generic status only: never a score, a list name or a reason (IMP-22).
        return {"status": "ok", "compliance": "Checks complete" if app.checks_complete else "Checks in progress"}

    def upload_session(self, actor_id: str, ctx: ToolCallContext, application_id: str,
                       document_type: str) -> dict[str, Any]:
        tool = "create_upload_session"
        actor = actor_from_id(actor_id)
        app, refused = self._own_application(tool, actor, ctx, application_id)
        if refused:
            return refused
        if not app.in_progress:
            cite = self.policy.channel_rules["upload_requires_open_application"]
            self.audit.record(actor_id=actor.id, event_type="POLICY_VIOLATION", tool=tool,
                              tier=tier_of(tool).value, subject_id=app.id, clause=cite)
            return {"status": "refused", "policy": cite}
        session_id = self._next("UPL")
        self.audit.record(actor_id=actor.id, event_type="UPLOAD_SESSION_CREATED", tool=tool,
                          tier=tier_of(tool).value, subject_id=app.id, payload={"document_type": document_type,
                                                                                "session_id": session_id})
        return {"status": "ok", "session_id": session_id,
                "upload_url": f"https://bank.example/secure-upload/{session_id}"}

    def disposition_alert(self, actor_id: str, alert_id: str, disposition: str,
                          rationale: str | None = None) -> dict[str, Any]:
        """CONFIRM (true match) or REJECT (false positive) an engine-proposed screening alert."""
        tool = "disposition_screening_alert"
        actor = actor_from_id(actor_id)
        alert = self.store.alerts.get(alert_id)
        config = self.policy.screening_config
        if alert is None or disposition not in ("true_match", "false_positive"):
            clause = config.clauses[PolicyReason.STATE_INVALID]
            self.audit.record(actor_id=actor.id, event_type="POLICY_VIOLATION", tool=tool,
                              tier=tier_of(tool).value, subject_id=alert_id, clause=clause)
            return {"status": "refused", "alert_id": alert_id, "policy": clause.to_payload()}

        action = Action.CONFIRM if disposition == "true_match" else Action.REJECT
        lists = frozenset({alert.list_name})
        if action is Action.REJECT and lists & self.policy.screening_lists and not actor.is_human:
            # closegate's REJECT branch does not look at always-human accounts,
            # so the list rule is applied here before the gate is asked.
            decision: Decision = RequireHumanApproval(config.clauses[PolicyReason.ACCOUNT_FORCED_HUMAN])
        else:
            decision = evaluate(
                action=action,
                match=MatchContext(match_id=alert.id, state=_GATE_OPEN_STATE if alert.state == PROPOSED
                                   else alert.state, proposed_by=alert.proposed_by, source="engine",
                                   match_type="screening_alert", amount_usd=Decimal("0")),
                actor=_ctx_for(actor), match_account_codes=lists, rationale=rationale, config=config,
            )
            decision = self._no_agent_above_t1(tool, actor, decision)
        before = alert.state
        if isinstance(decision, Allow):
            alert.state = CONFIRMED if action is Action.CONFIRM else DISCOUNTED
            self.audit.record(actor_id=actor.id, event_type=f"ALERT_{alert.state}", tool=tool,
                              tier=tier_of(tool).value, subject_id=alert.id, before_state=before,
                              after_state=alert.state, rationale=rationale)
            return {"status": alert.state.lower(), "alert_id": alert.id}
        event = "APPROVAL_REQUIRED" if isinstance(decision, RequireHumanApproval) else "POLICY_VIOLATION"
        self.audit.record(actor_id=actor.id, event_type=event, tool=tool, tier=tier_of(tool).value,
                          subject_id=alert.id, before_state=before, after_state=before,
                          clause=decision.clause, rationale=rationale)
        return {"status": "pending_approval" if event == "APPROVAL_REQUIRED" else "refused",
                "alert_id": alert.id, **self._envelope(decision)}
