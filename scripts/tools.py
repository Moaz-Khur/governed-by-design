#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate tools.yml and generate the "Tools and open-source projects" appendix.

Reads tools.yml (validated against scripts/schema/tools.schema.json) and
series.yml, and writes one appendix per book:

    latex/common/tools-appendix-governance.tex
    latex/common/tools-appendix-architecture.tex
    latex/common/tools-appendix-implementation.tex

Each appendix lists the tools named for that book's chapters, grouped by
control objective (a tool's first control is its group).

It also checks the Tooling boxes (\\begin{toolbox}) in latex/*/chapters/*.tex:
every link in a box must be a tool in tools.yml that lists the chapter, and a
box that names an Esploro Group tool must name at least two tools from
elsewhere and say who publishes it. Links to Esploro tools outside a Tooling
box are not allowed, so there is one consistent mechanism.

The web reader builds web/data/tools.json from the same file
(web/scripts/build-tools.mjs).

Usage:
    python3 scripts/tools.py            # validate and regenerate the appendices
    python3 scripts/tools.py --check    # validate; fail if an appendix is stale
    python3 scripts/tools.py --boxes    # list the Tooling boxes per chapter
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import gbd_data as d

TOOLS_FILE = d.ROOT / "tools.yml"
TOOLS_SCHEMA = d.ROOT / "scripts" / "schema" / "tools.schema.json"
LATEX_DIR = d.ROOT / "latex"
OUT_DIR = LATEX_DIR / "common"

BOOKS = {
    "governance": ("GOV", "Governance \\& Risk"),
    "architecture": ("ARC", "Architecture \\& Strategy"),
    "implementation": ("IMP", "Implementation \\& Operations"),
}

# Words that must never appear (unreleased projects).
FORBIDDEN = re.compile(r"\b(carveout|regulog|scrat)\b", re.IGNORECASE)
# The old book and part letters are retired.
RETIRED = re.compile(r"\b(Book|Part) [ABC]\b")

TOOLBOX = re.compile(r"\\begin\{toolbox\}(.*?)\\end\{toolbox\}", re.DOTALL)
LINK = re.compile(r"\\(?:href|url)\{([^}]+)\}")
ESPLORO_REPO = re.compile(r"https://github\.com/esploro-group/([A-Za-z0-9_.-]+)")
DISCLOSURE = re.compile(r"published by Esploro Group", re.IGNORECASE)

TEX_SPECIALS = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def tex(text) -> str:
    return "".join(TEX_SPECIALS.get(ch, ch) for ch in str(text))


def norm_url(url: str) -> str:
    return url.strip().rstrip("/").lower()


def chapter_counts(series: dict) -> dict[str, int]:
    """Chapter count per prefix for the UK volume's books (GOV -> 15, ...)."""
    counts = {}
    for vol in series.get("volumes", []):
        for book in vol.get("books") or []:
            prefix = book.get("prefix") or d.BOOK_PREFIXES.get(book["id"])
            if prefix:
                counts[prefix] = max(counts.get(prefix, 0), int(book.get("chapters", 0)))
    return counts


def load_tools(series: dict) -> tuple[dict, list[str]]:
    data = d.load_yaml(TOOLS_FILE)
    errors = [f"tools.yml: {e}" for e in d.schema_errors(data, d.load_schema(TOOLS_SCHEMA))]
    if errors:
        return data, errors

    raw = TOOLS_FILE.read_text(encoding="utf-8")
    if FORBIDDEN.search(raw):
        errors.append("tools.yml: mentions an unreleased project")
    if RETIRED.search(raw):
        errors.append("tools.yml: uses a retired Book/Part letter; use the book title")

    counts = chapter_counts(series)
    controls = data["controls"]
    ids, urls = set(), set()
    by_control: dict[str, list[dict]] = defaultdict(list)
    for i, tool in enumerate(data["tools"]):
        where = f"tools.yml: tools[{i}] ({tool['id']})"
        if tool["id"] in ids:
            errors.append(f"{where}: duplicate id")
        ids.add(tool["id"])
        if norm_url(tool["url"]) in urls:
            errors.append(f"{where}: duplicate url {tool['url']}")
        urls.add(norm_url(tool["url"]))
        if tool["as_at"] != data["as_at"]:
            errors.append(f"{where}: as_at {tool['as_at']} differs from the file's as_at {data['as_at']}")
        is_esploro_url = bool(ESPLORO_REPO.match(tool["url"]))
        if tool["esploro"] != is_esploro_url:
            errors.append(f"{where}: esploro is {tool['esploro']} but the url says otherwise")
        if tool["esploro"] and tool["maintainer"] != "Esploro Group":
            errors.append(f"{where}: an Esploro tool's maintainer must be 'Esploro Group'")
        for c in tool["controls"]:
            if c not in controls:
                errors.append(f"{where}: unknown control '{c}' (add it to controls:)")
            by_control[c].append(tool)
        for ch in tool["chapters"]:
            m = d.CHAPTER_ID.match(ch)
            if not m or m["prefix"] != m["book"]:
                errors.append(f"{where}: chapter '{ch}' is not a UK volume chapter id")
            elif int(m["num"]) < 1 or int(m["num"]) > counts.get(m["book"], 0):
                errors.append(f"{where}: chapter '{ch}' does not exist (series.yml has {counts.get(m['book'], 0)})")

    # An Esploro tool never stands alone for a control objective.
    for c, tools in by_control.items():
        if any(t["esploro"] for t in tools) and all(t["esploro"] for t in tools):
            errors.append(f"tools.yml: control '{c}' lists only Esploro tools; add an alternative")
    for c in controls:
        if c not in by_control:
            errors.append(f"tools.yml: control '{c}' is not used by any tool")
    return data, errors


def book_groups(data: dict, book: str) -> list[tuple[str, list[dict]]]:
    """Tools named for this book's chapters, grouped by their first control.

    In each group, Esploro tools come after the others and never outnumber them.
    """
    prefix = BOOKS[book][0]
    groups: dict[str, list[dict]] = defaultdict(list)
    for tool in data["tools"]:
        if any(ch.startswith(prefix + "-") for ch in tool["chapters"]):
            groups[tool["controls"][0]].append(tool)
    out = []
    for control in data["controls"]:
        if control in groups:
            tools = sorted(groups[control], key=lambda t: (t["esploro"], t["name"].lower()))
            out.append((control, tools))
    return out


def group_errors(data: dict) -> list[str]:
    errors = []
    for book in BOOKS:
        for control, tools in book_groups(data, book):
            esp = [t["id"] for t in tools if t["esploro"]]
            if len(esp) > len(tools) - len(esp):
                errors.append(
                    f"tools.yml: in the {book} appendix, group '{control}' would list more "
                    f"Esploro tools ({', '.join(esp)}) than alternatives; name an alternative "
                    f"for a {BOOKS[book][0]} chapter"
                )
    return errors


def chapter_numbers(tool: dict, prefix: str) -> str:
    nums = sorted(int(ch.split("-")[-1]) for ch in tool["chapters"] if ch.startswith(prefix + "-"))
    return ", ".join(str(n) for n in nums)


def render(data: dict, book: str) -> str:
    prefix, title = BOOKS[book]
    controls = data["controls"]
    groups = book_groups(data, book)
    n_tools = len({t["id"] for _, ts in groups for t in ts})
    has_esploro = any(t["esploro"] for _, ts in groups for t in ts)
    month = {"01": "January", "02": "February", "03": "March", "04": "April", "05": "May",
             "06": "June", "07": "July", "08": "August", "09": "September", "10": "October",
             "11": "November", "12": "December"}
    year, mm = data["as_at"].split("-")
    as_at = f"{month[mm]} {year}"

    lines = [
        "% Generated by scripts/tools.py from tools.yml. Do not edit by hand:",
        "% edit tools.yml and run `make tools`.",
        "\\chapter{Tools and Open-Source Projects}\\label{app:tools}",
        "",
        f"This appendix lists {n_tools} open-source tools, protocols and published frameworks that "
        "can help implement the control objectives discussed in this book, grouped by control "
        "objective. They were chosen for their fit to the chapters, not for their popularity, and "
        "the list is not exhaustive. A listing is not an endorsement: check each tool's licence, "
        "maturity, support and security record against your firm's own standards before you rely "
        "on it. The Tooling boxes in the chapters point here.",
        "",
        f"Licences and maturity are stated as at {as_at}. Open-source projects change quickly, so "
        "check the project's own site for its current state.",
        "",
        "Esploro Group publishes some of these tools; they are marked, and the book does not depend "
        "on them. "
        + ("A tool marked \\publishermark\\ is published by Esploro Group, which also publishes "
           "this book through Esploro Group Press. Each control objective that lists one also lists "
           "at least one alternative from elsewhere, and none of them is a recommendation."
           if has_esploro else
           "None of the tools listed for this book is one of them."),
        "",
        "The list is kept in \\path{tools.yml} in the source repository, and the web reader has a "
        "version that can be filtered by category and book. To suggest a tool, or a correction, "
        "use the ``Suggest a tool'' issue form, and say whether you are affiliated with the tool.",
        "",
        f"The Chapters column gives chapters of \\emph{{{title}}}.",
        "",
    ]

    for control, tools in groups:
        lines += [
            f"\\section*{{{tex(controls[control])}}}",
            "",
            "{\\small",
            # Column widths plus the three inter-column gaps must stay within \\textwidth,
            # and the Chapters column must fit its own header.
            "\\begin{longtable}{@{}>{\\raggedright\\arraybackslash}p{0.22\\textwidth}"
            ">{\\raggedright\\arraybackslash}p{0.43\\textwidth}"
            ">{\\raggedright\\arraybackslash}p{0.10\\textwidth}"
            ">{\\raggedright\\arraybackslash}p{0.13\\textwidth}@{}}",
            "\\toprule",
            "Tool & What it helps with & Chapters & Licence \\\\",
            "\\midrule",
            "\\endhead",
        ]
        for t in tools:
            mark = "\\,\\publishermark" if t["esploro"] else ""
            name = f"\\textbf{{\\href{{{t['url']}}}{{{tex(t['name'])}}}}}{mark}"
            url = f"{{\\footnotesize\\url{{{t['url']}}}}}"
            also = [controls[c] for c in t["controls"][1:]]
            what = tex(t["what"])
            if also:
                what += " \\emph{Also:} " + tex("; ".join(a[0].lower() + a[1:] for a in also)) + "."
            status = f"{{\\footnotesize\\emph{{Status:}} {tex(t['status'])}"
            if t["esploro"]:
                status += " Published by Esploro Group."
            status += "}"
            lines.append(
                f"{name}\\newline {url} & {what}\\newline {status} & "
                f"{chapter_numbers(t, prefix)} & {tex(t['licence'])} \\\\"
            )
            lines.append("\\addlinespace")
        lines += ["\\bottomrule", "\\end{longtable}", "}", ""]
    return "\n".join(lines).rstrip() + "\n"


def box_errors(data: dict) -> tuple[list[str], dict[str, list[list[str]]]]:
    """Check every Tooling box; return errors and the tools named per chapter."""
    by_url = {norm_url(t["url"]): t for t in data["tools"]}
    esploro_ids = {t["id"] for t in data["tools"] if t["esploro"]}
    errors: list[str] = []
    boxes: dict[str, list[list[str]]] = {}
    for book in BOOKS:
        for path in sorted((LATEX_DIR / book / "chapters").glob("*.tex")):
            text = path.read_text(encoding="utf-8")
            chapter = path.stem
            name = d.rel(path)
            for m in TOOLBOX.finditer(text):
                body = m.group(1)
                named: list[str] = []
                for url in LINK.findall(body):
                    tool = by_url.get(norm_url(url))
                    if not tool:
                        errors.append(f"{name}: Tooling box links {url}, which is not a tools.yml url")
                        continue
                    if chapter not in tool["chapters"]:
                        errors.append(f"{name}: Tooling box names {tool['id']}, but tools.yml does not list {chapter} for it")
                    if tool["id"] not in named:
                        named.append(tool["id"])
                esp = [t for t in named if t in esploro_ids]
                others = [t for t in named if t not in esploro_ids]
                if esp:
                    if len(others) < 2:
                        errors.append(f"{name}: a Tooling box naming {', '.join(esp)} must name at least two other tools")
                    if not DISCLOSURE.search(re.sub(r"\s+", " ", body)):
                        errors.append(f"{name}: a Tooling box naming {', '.join(esp)} must say it is published by Esploro Group")
                if not named:
                    errors.append(f"{name}: empty Tooling box")
                if FORBIDDEN.search(body):
                    errors.append(f"{name}: Tooling box mentions an unreleased project")
                boxes.setdefault(chapter, []).append(named)
            outside = TOOLBOX.sub("", text)
            for repo in ESPLORO_REPO.findall(outside):
                if repo != "governed-by-design":
                    errors.append(f"{name}: link to esploro-group/{repo} outside a Tooling box; move it into one")
    return errors, boxes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if a generated appendix is stale")
    ap.add_argument("--boxes", action="store_true", help="list the Tooling boxes per chapter")
    args = ap.parse_args()

    series, errors = d.load_series()
    data, terrs = load_tools(series)
    errors += terrs
    if not terrs:
        errors += group_errors(data)
        berrs, boxes = box_errors(data)
        errors += berrs
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1

    if args.boxes:
        total = 0
        for chapter in sorted(boxes, key=d.chapter_sort_key):
            for named in boxes[chapter]:
                total += 1
                print(f"{chapter}: {', '.join(named)}")
        print(f"{total} Tooling boxes")
        return 0

    stale = []
    for book in BOOKS:
        out = OUT_DIR / f"tools-appendix-{book}.tex"
        content = render(data, book)
        current = out.read_text(encoding="utf-8") if out.exists() else None
        if current == content:
            continue
        if args.check:
            stale.append(d.rel(out))
        else:
            out.write_text(content, encoding="utf-8")
            print(f"wrote {d.rel(out)}")
    if stale:
        for s in stale:
            print(f"error: {s} is stale; run `make tools` and commit the result", file=sys.stderr)
        return 1
    n = len(data["tools"])
    n_esp = sum(t["esploro"] for t in data["tools"])
    print(f"tools.yml: {n} tools ({n_esp} published by Esploro Group), {sum(len(v) for v in boxes.values())} Tooling boxes; OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
