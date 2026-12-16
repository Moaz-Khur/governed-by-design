"""
Append-only audit log for gated tool calls.
Reference: Implementation & Operations, IMP-5 (decision logging), IMP-16 (Observability);
Governance & Risk, GOV-9 (control evidence)

Each row records who acted, through which tool and tier, what the gate
decided, and the verbatim rule that decided it (rule_text + rule_source),
with the policy file's SHA-256 so an auditor can tie the row to the exact
policy version.

The table copies the pattern closegate's engine uses for its own
audit_events table: SQLite triggers reject UPDATE and DELETE. Every row is
also delivered to closegate_policy.audit subscribers as a
closegate_policy.audit.AuditEvent, so alerting or SIEM export can hook in
the same way it does for closegate.

SQLite is for the demo. A bank would write to a store with retention and
immutability controls (WORM object storage, a ledger database) and export
to its SIEM.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from typing import Any

from closegate_policy.audit import AuditEvent, emit
from closegate_policy.clauses import PolicyClause
from closegate_policy.clock import gate_now_utc

SCHEMA = """
CREATE TABLE IF NOT EXISTS gate_audit (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  ts            TEXT NOT NULL,
  actor_id      TEXT NOT NULL,
  event_type    TEXT NOT NULL,
  tool          TEXT NOT NULL,
  tier          TEXT NOT NULL,
  subject_id    TEXT,
  before_state  TEXT,
  after_state   TEXT,
  reason        TEXT,
  rule_text     TEXT,
  rule_source   TEXT,
  policy_id     TEXT NOT NULL,
  policy_sha256 TEXT NOT NULL,
  rationale     TEXT,
  payload_json  TEXT
);
CREATE TRIGGER IF NOT EXISTS gate_audit_no_update
BEFORE UPDATE ON gate_audit
BEGIN SELECT RAISE(ABORT, 'gate_audit is append-only'); END;
CREATE TRIGGER IF NOT EXISTS gate_audit_no_delete
BEFORE DELETE ON gate_audit
BEGIN SELECT RAISE(ABORT, 'gate_audit is append-only'); END;
"""


class AuditLog:
    """Append-only, thread-safe audit table."""

    def __init__(self, path: str = ":memory:", *, policy_id: str, policy_sha256: str):
        self._conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)
        self._lock = threading.Lock()
        self.policy_id = policy_id
        self.policy_sha256 = policy_sha256

    def record(
        self,
        *,
        actor_id: str,
        event_type: str,
        tool: str,
        tier: str,
        subject_id: str | None = None,
        before_state: str | None = None,
        after_state: str | None = None,
        clause: PolicyClause | dict[str, str] | None = None,
        rationale: str | None = None,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        cited = clause.to_payload() if isinstance(clause, PolicyClause) else (clause or {})
        row = {
            "ts": gate_now_utc().isoformat(),
            "actor_id": actor_id,
            "event_type": event_type,
            "tool": tool,
            "tier": tier,
            "subject_id": subject_id,
            "before_state": before_state,
            "after_state": after_state,
            "reason": cited.get("reason"),
            "rule_text": cited.get("rule_text"),
            "rule_source": cited.get("rule_source"),
            "policy_id": self.policy_id,
            "policy_sha256": self.policy_sha256,
            "rationale": rationale,
            "payload_json": json.dumps(payload or {}, default=str, sort_keys=True),
        }
        with self._lock:
            cur = self._conn.execute(
                f"INSERT INTO gate_audit ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})",
                tuple(row.values()),
            )
            row["id"] = cur.lastrowid
        emit(AuditEvent(
            ts=row["ts"],
            actor_id=actor_id,
            event_type=event_type,
            match_id=subject_id,
            before_state=before_state,
            after_state=after_state,
            rationale=rationale,
            rule_text=row["rule_text"],
            rule_source=row["rule_source"],
            payload={"tool": tool, "tier": tier, "reason": row["reason"], "policy_id": self.policy_id,
                     "policy_sha256": self.policy_sha256, **(payload or {})},
        ))
        return row

    def rows(self, subject_id: str | None = None) -> list[dict[str, Any]]:
        sql, args = "SELECT * FROM gate_audit", ()
        if subject_id is not None:
            sql, args = sql + " WHERE subject_id = ?", (subject_id,)
        with self._lock:
            return [dict(r) for r in self._conn.execute(sql + " ORDER BY id", args)]

    def execute_raw(self, sql: str) -> None:
        """For tests that prove the table is append-only."""
        with self._lock:
            self._conn.execute(sql)
