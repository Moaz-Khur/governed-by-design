#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate the chapter exercises and print a coverage table.

Every file at exercises/<book>/<CHAPTER-ID>.yml is checked against
exercises/schema.json and against these rules:

- the file name, `chapter` and `book` agree, and the chapter exists as
  latex/<book>/chapters/<CHAPTER-ID>.tex;
- every exercise id is unique across the series and starts with the
  chapter id in lower case (gov-4-ex1 belongs to GOV-4);
- every `lab.path` exists in the repository.

Usage:
    python3 scripts/exercises.py              # validate, print a text table
    python3 scripts/exercises.py --markdown   # validate, print a Markdown table
    python3 scripts/exercises.py --quiet      # validate only
    python3 scripts/exercises.py --strict     # also fail if a chapter has
                                              # no file, or fewer than 3 or
                                              # more than 5 exercises

Exit status is 1 if any file is invalid (or, with --strict, if coverage
is incomplete).
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter

import gbd_data as d

EXERCISES_DIR = d.ROOT / "exercises"
SCHEMA_FILE = EXERCISES_DIR / "schema.json"
BOOKS = list(d.BOOK_PREFIXES)  # governance, architecture, implementation
LEVELS = ["foundation", "practitioner", "advanced"]
MIN_PER_CHAPTER, MAX_PER_CHAPTER = 3, 5


def chapter_ids(book: str) -> list[str]:
    """Chapter ids that have a LaTeX file, in numeric order."""
    chapters = d.ROOT / "latex" / book / "chapters"
    ids = [p.stem for p in chapters.glob("*.tex") if d.CHAPTER_ID.match(p.stem)]
    return sorted(ids, key=lambda c: (len(c.split("-")), int(c.rsplit("-", 1)[1]), c))


def validate(schema: dict) -> tuple[dict[str, list], list[str]]:
    """Return ({chapter_id: [exercise, ...]}, [error, ...])."""
    errors: list[str] = []
    by_chapter: dict[str, list] = {}
    seen_ids: dict[str, str] = {}

    if not EXERCISES_DIR.is_dir():
        return by_chapter, [f"{d.rel(EXERCISES_DIR)}: directory missing"]

    for path in sorted(EXERCISES_DIR.rglob("*.y*ml")):
        where = d.rel(path)
        book = path.parent.name
        if path.parent.parent != EXERCISES_DIR or book not in BOOKS:
            errors.append(f"{where}: must be at exercises/<{'|'.join(BOOKS)}>/<CHAPTER-ID>.yml")
            continue
        try:
            data = d.load_yaml(path)
        except Exception as exc:  # yaml.YAMLError and friends
            errors.append(f"{where}: YAML error: {exc}")
            continue

        problems = d.schema_errors(data, schema)
        errors.extend(f"{where}: {p}" for p in problems)
        if not isinstance(data, dict):
            continue

        chapter = data.get("chapter")
        if chapter != path.stem:
            errors.append(f"{where}: chapter '{chapter}' does not match the file name '{path.stem}'")
        if data.get("book") != book:
            errors.append(f"{where}: book '{data.get('book')}' does not match the directory '{book}'")
        m = d.CHAPTER_ID.match(str(chapter or ""))
        if m and d.BOOK_PREFIXES.get(book) != m.group("book"):
            errors.append(f"{where}: chapter '{chapter}' does not belong to book '{book}'")
        tex = d.ROOT / "latex" / book / "chapters" / f"{chapter}.tex"
        if chapter and not tex.is_file():
            errors.append(f"{where}: no chapter file {d.rel(tex)}")

        exercises = data.get("exercises") or []
        by_chapter[str(chapter)] = exercises
        prefix = f"{str(chapter).lower()}-ex"
        for i, ex in enumerate(exercises):
            if not isinstance(ex, dict):
                continue
            ex_id = ex.get("id", f"#{i}")
            if ex_id in seen_ids:
                errors.append(f"{where}: duplicate exercise id '{ex_id}' (also in {seen_ids[ex_id]})")
            else:
                seen_ids[ex_id] = where
            if isinstance(ex_id, str) and not re.fullmatch(re.escape(prefix) + r"[0-9]+", ex_id):
                errors.append(f"{where}: exercise id '{ex_id}' should look like '{prefix}<n>'")
            lab = ex.get("lab")
            if isinstance(lab, dict) and isinstance(lab.get("path"), str):
                target = d.ROOT / lab["path"]
                if not target.exists():
                    errors.append(f"{where}: {ex_id}: lab.path '{lab['path']}' does not exist")
    return by_chapter, errors


def coverage_rows(by_chapter: dict[str, list]):
    for book in BOOKS:
        for ch in chapter_ids(book):
            exs = [e for e in by_chapter.get(ch, []) if isinstance(e, dict)]
            levels = Counter(e.get("level") for e in exs)
            types = Counter(e.get("type") for e in exs)
            minutes = sum(e.get("minutes", 0) for e in exs if isinstance(e.get("minutes"), int))
            yield {
                "book": book,
                "chapter": ch,
                "count": len(exs),
                "levels": "/".join(str(levels.get(lv, 0)) for lv in LEVELS),
                "labs": types.get("lab", 0),
                "minutes": minutes,
                "types": ", ".join(f"{t}" + (f" x{n}" if n > 1 else "") for t, n in sorted(types.items())),
            }


def coverage_errors(rows) -> list[str]:
    out = []
    for r in rows:
        if r["count"] == 0:
            out.append(f"{r['chapter']}: no exercises")
        elif not MIN_PER_CHAPTER <= r["count"] <= MAX_PER_CHAPTER:
            out.append(f"{r['chapter']}: {r['count']} exercises (want {MIN_PER_CHAPTER}-{MAX_PER_CHAPTER})")
    return out


def print_text(rows) -> None:
    head = f"{'Chapter':<9} {'Ex':>3} {'F/P/A':>7} {'Labs':>4} {'Min':>5}  Types"
    print(head)
    print("-" * len(head))
    for r in rows:
        print(f"{r['chapter']:<9} {r['count']:>3} {r['levels']:>7} {r['labs']:>4} {r['minutes']:>5}  {r['types']}")


def print_markdown(rows) -> None:
    print("| Chapter | Exercises | Foundation / Practitioner / Advanced | Labs | Minutes | Types |")
    print("|---|---:|:-:|---:|---:|---|")
    for r in rows:
        print(f"| {r['chapter']} | {r['count']} | {r['levels']} | {r['labs']} | {r['minutes']} | {r['types']} |")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--markdown", action="store_true", help="print the coverage table as Markdown")
    ap.add_argument("--quiet", action="store_true", help="validate only")
    ap.add_argument("--strict", action="store_true", help="require 3-5 exercises for every chapter")
    args = ap.parse_args(argv)

    schema = d.load_schema(SCHEMA_FILE)
    by_chapter, errors = validate(schema)
    rows = list(coverage_rows(by_chapter))
    if args.strict:
        errors.extend(coverage_errors(rows))

    if not args.quiet:
        (print_markdown if args.markdown else print_text)(rows)
        total = sum(r["count"] for r in rows)
        covered = sum(1 for r in rows if r["count"])
        labs = sum(r["labs"] for r in rows)
        print(f"\n{total} exercises ({labs} labs) across {covered}/{len(rows)} chapters.")

    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
