"""
Load bank_policy.yaml into closegate's own types.
Reference: Implementation & Operations, IMP-5 (Policy Enforcement)

closegate's gate (closegate_policy.gate.evaluate) takes a PolicyConfig whose
clauses carry verbatim rule text and a JSON pointer to where the rule lives.
This module builds that PolicyConfig from bank_policy.yaml and the
jurisdiction profile, so every decision the gate returns can be quoted in
the audit log exactly as written.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path

import yaml
from closegate_policy.clauses import PolicyClause, PolicyReason
from closegate_policy.gate import PolicyConfig

from governance.jurisdiction import JurisdictionProfile

DEFAULT_POLICY_PATH = Path(__file__).resolve().parents[1] / "bank_policy.yaml"
# How rule_source pointers name the file: relative to code/implementation.
SOURCE_NAME = "integrations/closegate/bank_policy.yaml"


@dataclass(frozen=True)
class BankPolicy:
    """closegate PolicyConfig plus the bank-specific pieces it does not model."""

    policy_id: str
    sha256: str
    config: PolicyConfig
    screening_config: PolicyConfig
    screening_lists: frozenset[str]
    channel_rules: dict[str, dict[str, str]]
    currency: str


def _clause(reason: PolicyReason, text: str, pointer: str) -> PolicyClause:
    return PolicyClause(reason=reason, rule_text=" ".join(text.split()), rule_source=f"{SOURCE_NAME}#{pointer}")


def load_bank_policy(profile: JurisdictionProfile, path: Path | None = None) -> BankPolicy:
    """Build the gate configuration. Fails loudly if a rule the gate needs is missing."""
    path = path or DEFAULT_POLICY_PATH
    data = path.read_bytes()
    raw = yaml.safe_load(data)

    rules = raw["rules"]
    missing = {r.value for r in PolicyReason} - set(rules)
    if missing:
        raise ValueError(f"{path}: no rule text for {sorted(missing)}")
    clauses = {PolicyReason(name): _clause(PolicyReason(name), text, f"/rules/{name}") for name, text in rules.items()}

    never_auto = raw.get("never_auto_release", {}) or {}
    strategy_clauses = {
        name: _clause(PolicyReason.STRATEGY_REQUIRES_HUMAN, text, f"/never_auto_release/{name}")
        for name, text in never_auto.items()
    }

    screening = raw["screening"]
    screening_clause = _clause(PolicyReason.ACCOUNT_FORCED_HUMAN, screening["rule"], "/screening/rule")
    channel_rules = {
        name: {"reason": name.upper(), "rule_text": " ".join(text.split()),
               "rule_source": f"{SOURCE_NAME}#/customer_channel/{name}"}
        for name, text in raw["customer_channel"].items()
    }
    config = PolicyConfig(
        # closegate names the field materiality_threshold_usd; the gate only
        # compares amounts against it, so it holds the profile's own currency.
        materiality_threshold_usd=Decimal(profile.human_review_threshold),
        always_human_accounts=frozenset(raw.get("always_human_accounts", [])),
        no_auto_confirm_match_types=frozenset(never_auto),
        clauses=clauses,
        strategy_clauses_by_match_type=strategy_clauses,
    )
    # Screening alerts go through the same gate: the lists play the part of
    # closegate's always-human accounts, and alerts carry no amount.
    screening_lists = frozenset(screening["always_human_lists"])
    screening_config = replace(
        config,
        always_human_accounts=screening_lists,
        no_auto_confirm_match_types=frozenset(),
        clauses={**clauses, PolicyReason.ACCOUNT_FORCED_HUMAN: screening_clause},
        strategy_clauses_by_match_type={},
    )
    return BankPolicy(
        policy_id=raw["policy_id"],
        sha256=hashlib.sha256(data).hexdigest(),
        config=config,
        screening_config=screening_config,
        screening_lists=screening_lists,
        channel_rules=channel_rules,
        currency=profile.currency,
    )
