# SPDX-License-Identifier: Apache-2.0
"""Shared helpers for the Governed by Design data files.

Loads series.yml, contributors.yml and the verification ledgers, and
validates them against the JSON Schemas in scripts/schema/ and
verification/schema/. Used by scripts/credits.py and scripts/verification.py.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install pyyaml jsonschema")

try:
    import jsonschema
except ImportError:  # pragma: no cover
    sys.exit("jsonschema is required: pip install pyyaml jsonschema")

ROOT = Path(__file__).resolve().parent.parent
SERIES_FILE = ROOT / "series.yml"
CONTRIBUTORS_FILE = ROOT / "contributors.yml"
VERIFICATION_DIR = ROOT / "verification"
LEDGER_SCHEMA = VERIFICATION_DIR / "schema" / "ledger.schema.json"
CONTRIBUTORS_SCHEMA = ROOT / "scripts" / "schema" / "contributors.schema.json"
SERIES_SCHEMA = ROOT / "scripts" / "schema" / "series.schema.json"


# Book ids and their chapter-id prefixes. Chapter ids are <prefix>-<n>
# (GOV-4, ARC-9, IMP-10); a jurisdiction annex adds the volume id to its
# parent's prefix (ARC-EU-7). Keep in step with series.yml and the schemas.
BOOK_PREFIXES = {"governance": "GOV", "architecture": "ARC", "implementation": "IMP"}
CHAPTER_ID = re.compile(r"^(?P<prefix>(?P<book>GOV|ARC|IMP)(?:-[A-Z]{2,8})?)-(?P<num>[0-9]+)$")


class _StringDateLoader(yaml.SafeLoader):
    """SafeLoader that keeps dates as ISO strings instead of datetime objects."""


def _timestamp_as_str(loader: yaml.SafeLoader, node: yaml.Node) -> str:
    return loader.construct_scalar(node)


_StringDateLoader.add_constructor("tag:yaml.org,2002:timestamp", _timestamp_as_str)


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as fh:
        return yaml.load(fh, Loader=_StringDateLoader)


def load_schema(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def schema_errors(data, schema: dict) -> list[str]:
    validator = jsonschema.Draft202012Validator(schema)
    out = []
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in err.absolute_path) or "(root)"
        out.append(f"{where}: {err.message}")
    return out


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def load_series() -> tuple[dict, list[str]]:
    data = load_yaml(SERIES_FILE)
    errors = [f"series.yml: {e}" for e in schema_errors(data, load_schema(SERIES_SCHEMA))]
    if not errors:
        ids = [v["id"] for v in data["volumes"]]
        for dup in {i for i in ids if ids.count(i) > 1}:
            errors.append(f"series.yml: duplicate volume id '{dup}'")
    return data, errors


def load_contributors(volume_ids: set[str]) -> tuple[list, list[str]]:
    data = load_yaml(CONTRIBUTORS_FILE) or []
    errors = [f"contributors.yml: {e}" for e in schema_errors(data, load_schema(CONTRIBUTORS_SCHEMA))]
    if errors:
        return data, errors
    seen = set()
    for i, c in enumerate(data):
        for v in c.get("volumes") or []:
            if v not in volume_ids:
                errors.append(f"contributors.yml: entry {i}: unknown volume '{v}'")
        if not c.get("name") and not c.get("credit_as"):
            errors.append(f"contributors.yml: entry {i}: give a name or a credit_as descriptor")
        key = c.get("github") or c.get("credit_as")
        if key in seen:
            errors.append(f"contributors.yml: entry {i}: duplicate contributor '{key}'")
        seen.add(key)
    return data, errors


def ledger_files() -> list[Path]:
    return sorted(
        p for p in VERIFICATION_DIR.glob("*/*.yml") if p.parent.name != "schema"
    )


def chapter_sort_key(chapter: str):
    """Sort GOV before ARC before IMP, then by chapter number (GOV-2 before GOV-10)."""
    m = CHAPTER_ID.match(chapter)
    if not m:
        return (99, chapter, 0)
    order = list(BOOK_PREFIXES.values()).index(m["book"])
    return (order, m["prefix"], int(m["num"]))


def load_ledgers(volume_ids: set[str]) -> tuple[list[tuple[Path, dict]], list[str]]:
    schema = load_schema(LEDGER_SCHEMA)
    ledgers, errors = [], []
    for path in ledger_files():
        name = rel(path)
        try:
            data = load_yaml(path)
        except yaml.YAMLError as exc:
            errors.append(f"{name}: YAML error: {exc}")
            continue
        errs = schema_errors(data, schema)
        if errs:
            errors.extend(f"{name}: {e}" for e in errs)
            continue
        if data["chapter"] != path.stem:
            errors.append(f"{name}: chapter '{data['chapter']}' does not match file name '{path.stem}'")
        if data["volume"] != path.parent.name:
            errors.append(f"{name}: volume '{data['volume']}' does not match directory '{path.parent.name}'")
        if data["volume"] not in volume_ids:
            errors.append(f"{name}: volume '{data['volume']}' is not in series.yml")
        m = CHAPTER_ID.match(data["chapter"])
        if not m or BOOK_PREFIXES[data["book"]] != m["book"]:
            errors.append(f"{name}: chapter '{data['chapter']}' does not belong to book '{data['book']}'")
        elif m["prefix"] != m["book"] and m["prefix"] != f"{m['book']}-{data['volume'].upper()}":
            errors.append(f"{name}: annex chapter '{data['chapter']}' should use the prefix {m['book']}-{data['volume'].upper()}")
        ids = [s["id"] for s in data["sources"]]
        for dup in sorted({i for i in ids if ids.count(i) > 1}):
            errors.append(f"{name}: duplicate source id '{dup}'")
        if data["status"] == "verified":
            errors.extend(f"{name}: {e}" for e in verified_rule_errors(data))
        ledgers.append((path, data))
    ledgers.sort(key=lambda t: (t[1].get("volume", ""), chapter_sort_key(t[1].get("chapter", ""))))
    return ledgers, errors


def verifier_key(v: dict) -> str:
    return (v.get("github") or v.get("name") or v.get("credit_as") or "").strip().lower()


def verified_rule_errors(data: dict) -> list[str]:
    """GOVERNANCE.md: a chapter is verified only with two independent
    verifiers, at least one of them a practitioner, and checked sources."""
    errs = []
    people = {verifier_key(v) for v in data["verified_by"]}
    if len(people) < 2:
        errs.append("status 'verified' needs at least two independent verifiers in verified_by")
    if not any(v["role"] == "practitioner-reviewer" for v in data["verified_by"]):
        errs.append("status 'verified' needs at least one verifier with role practitioner-reviewer")
    if not data["sources"]:
        errs.append("status 'verified' needs at least one primary source")
    if data["open_issues"]:
        errs.append("status 'verified' cannot have open_issues")
    return errs


def display_name(person: dict) -> str:
    """Name to print: the anonymous descriptor wins, then the name, then the login."""
    return (person.get("credit_as") or person.get("name") or person.get("github") or "").strip()
