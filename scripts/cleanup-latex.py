#!/usr/bin/env python3
"""
Cleanup script for pandoc-generated LaTeX files.
Removes pandoc artifacts while preserving content.
"""

import re
import sys
import os
from pathlib import Path


def simplify_label(label: str, chapter_prefix: str = "") -> str:
    """Simplify verbose pandoc labels to concise ones."""
    # Chapter labels: chapter-a1-ai-agents-meet-banking-reality -> ch:a1
    if label.startswith("chapter-"):
        match = re.match(r"chapter-([a-c])(\d+)", label, re.IGNORECASE)
        if match:
            return f"ch:{match.group(1).lower()}{match.group(2)}"
    return label


def cleanup_latex(content: str, filename: str = "") -> str:
    """Clean up pandoc artifacts from LaTeX content."""

    # 1. Remove \hypertarget{...}{%\n...\label{...}} wrapper pattern
    # Pattern: \hypertarget{label}{%
    #          \chapter{Title
    #          continued}\label{label}}
    #
    # We need to match across lines and handle the % at line end

    def replace_hypertarget(m):
        label = m.group(1)
        cmd = m.group(2)  # chapter, section, or subsection
        title = m.group(3)
        # Clean up title - normalize whitespace but preserve structure
        title = ' '.join(title.split())

        # Simplify chapter labels
        if cmd == 'chapter':
            simple_label = simplify_label(label)
        else:
            simple_label = label

        return f"\\{cmd}{{{title}}}\\label{{{simple_label}}}"

    # Match hypertarget wrapping chapter/section/subsection
    # The pattern handles:
    # - \hypertarget{label}{%
    # - \chapter{Title possibly
    # - spanning lines}\label{label}}
    pattern = r'\\hypertarget\{([^}]+)\}\{%\s*\n\\(chapter|section|subsection)\{((?:[^{}]|\{[^{}]*\})*)\}\\label\{[^}]+\}\}'
    content = re.sub(pattern, replace_hypertarget, content, flags=re.MULTILINE)

    # 2. Remove standalone \tightlist commands
    content = re.sub(r'\\tightlist\n', '', content)

    # 3. Remove \def\labelenumi{\arabic{enumi}.} lines
    content = re.sub(r'\\def\\labelenumi\{\\arabic\{enumi\}\.\}\n', '', content)

    # 4. Remove horizontal rules: \begin{center}\rule{0.5\linewidth}{0.5pt}\end{center}
    content = re.sub(r'\\begin\{center\}\\rule\{[^}]+\}\{[^}]+\}\\end\{center\}\n*', '', content)

    # 5. Clean up excessive blank lines (more than 2 consecutive)
    content = re.sub(r'\n{3,}', '\n\n', content)

    return content


def process_file(filepath: Path, dry_run: bool = False) -> bool:
    """Process a single LaTeX file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original = f.read()

        cleaned = cleanup_latex(original, str(filepath))

        if cleaned != original:
            if dry_run:
                print(f"Would modify: {filepath}")
            else:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(cleaned)
                print(f"Cleaned: {filepath}")
            return True
        else:
            print(f"No changes: {filepath}")
            return False
    except Exception as e:
        print(f"Error processing {filepath}: {e}", file=sys.stderr)
        return False


def process_directory(dirpath: Path, dry_run: bool = False) -> int:
    """Process all .tex files in a directory."""
    count = 0
    for tex_file in sorted(dirpath.glob("*.tex")):
        if process_file(tex_file, dry_run):
            count += 1
    return count


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Clean pandoc artifacts from LaTeX files")
    parser.add_argument("paths", nargs="+", help="Files or directories to process")
    parser.add_argument("--dry-run", "-n", action="store_true",
                        help="Show what would be done without making changes")

    args = parser.parse_args()

    total = 0
    for path_str in args.paths:
        path = Path(path_str)
        if path.is_file():
            if process_file(path, args.dry_run):
                total += 1
        elif path.is_dir():
            total += process_directory(path, args.dry_run)
        else:
            print(f"Not found: {path}", file=sys.stderr)

    print(f"\nTotal files {'would be ' if args.dry_run else ''}modified: {total}")


if __name__ == "__main__":
    main()
