#!/usr/bin/env python3
"""
Fix broken inline lists in LaTeX files.
These are lists that pandoc merged into paragraphs instead of proper list environments.

Patterns to fix:
1. \textbf{...} - item1 - item2 - item3  -> \begin{itemize}
2. \textbf{...} 1. item 2. item 3. item  -> \begin{enumerate}
"""

import re
import sys
from pathlib import Path


def fix_inline_itemize(content: str) -> str:
    """Fix inline bullet lists that should be itemize environments."""

    # Pattern: text followed by " - " items spanning multiple lines
    # We need to join lines first, then split

    # Find paragraphs that contain " - " pattern after a colon or bold text
    lines = content.split('\n')
    result_lines = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Check if this line starts a broken itemize list
        # Pattern: ends with ": - " or "} - " followed by text
        if re.search(r'(?::|\\textbf\{[^}]+\})\s*-\s+[A-Z]', line):
            # Collect the full paragraph (until empty line or section command)
            para_lines = [line]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].startswith('\\'):
                para_lines.append(lines[j])
                j += 1

            # Join the paragraph
            full_para = ' '.join(para_lines)

            # Check if it's really a list (multiple " - " items)
            if full_para.count(' - ') >= 2:
                # Extract the intro text before first " - "
                match = re.match(r'^(.*?)\s*-\s+', full_para)
                if match:
                    intro = match.group(1).strip()
                    rest = full_para[match.end()-1:].strip()  # Keep from the first item

                    # Split by " - " to get items
                    items = re.split(r'\s+-\s+', rest)
                    items = [item.strip() for item in items if item.strip()]

                    if len(items) >= 2:
                        result_lines.append(intro)
                        result_lines.append('')
                        result_lines.append('\\begin{itemize}')
                        for item in items:
                            result_lines.append(f'\\item {item}')
                        result_lines.append('\\end{itemize}')
                        i = j
                        continue

            # If not a proper list, keep original
            result_lines.append(line)
            i += 1
        else:
            result_lines.append(line)
            i += 1

    return '\n'.join(result_lines)


def fix_inline_enumerate(content: str) -> str:
    """Fix inline numbered lists that should be enumerate environments."""

    lines = content.split('\n')
    result_lines = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Check if this line starts a broken enumerate list
        # Pattern: text followed by "1. " or "} 1. "
        if re.search(r'(?::|\\textbf\{[^}]+\})\s*1\.\s+', line):
            # Collect the full paragraph
            para_lines = [line]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].startswith('\\'):
                para_lines.append(lines[j])
                j += 1

            # Join the paragraph
            full_para = ' '.join(para_lines)

            # Check if it's really a numbered list (has "2." somewhere)
            if re.search(r'\s+2\.\s+', full_para):
                # Extract the intro text before "1."
                match = re.match(r'^(.*?)\s*1\.\s+', full_para)
                if match:
                    intro = match.group(1).strip()
                    rest = full_para[match.end():].strip()  # Start after "1. "

                    # Split by number patterns (2., 3., etc.)
                    items = re.split(r'\s+\d+\.\s+', rest)
                    # First item is from position 0 to first split
                    items = [items[0]] + [item.strip() for item in items[1:] if item.strip()]
                    items = [item.strip() for item in items if item.strip()]

                    if len(items) >= 2:
                        result_lines.append(intro)
                        result_lines.append('')
                        result_lines.append('\\begin{enumerate}')
                        for item in items:
                            result_lines.append(f'\\item {item}')
                        result_lines.append('\\end{enumerate}')
                        i = j
                        continue

            result_lines.append(line)
            i += 1
        else:
            result_lines.append(line)
            i += 1

    return '\n'.join(result_lines)


def simplify_tables(content: str) -> str:
    """Simplify verbose longtable format to cleaner tabular."""

    # Replace complex longtable headers with simpler format
    # This is a simplified approach - just clean up the minipage wrappers in headers

    # Pattern for minipage header cells
    minipage_pattern = r'\\begin\{minipage\}\[b\]\{\\linewidth\}\\raggedright\n([^\n]+)\n\\end\{minipage\}'
    content = re.sub(minipage_pattern, r'\1', content)

    return content


def fix_list_item_formatting(content: str) -> str:
    """Clean up verbose list item formatting (item on separate line from content)."""

    # Pattern: \item followed by newline and indented content
    # Convert to: \item content on same line
    pattern = r'\\item\n\s+([^\n]+)'
    content = re.sub(pattern, r'\\item \1', content)

    return content


def process_file(filepath: Path, dry_run: bool = False) -> bool:
    """Process a single LaTeX file."""

    content = filepath.read_text()
    original = content

    # Apply fixes
    content = fix_inline_itemize(content)
    content = fix_inline_enumerate(content)
    content = simplify_tables(content)
    content = fix_list_item_formatting(content)

    if content != original:
        if not dry_run:
            filepath.write_text(content)
        return True
    return False


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Fix broken LaTeX lists')
    parser.add_argument('path', nargs='?', default='latex',
                       help='Path to LaTeX directory or file')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be changed without modifying files')
    args = parser.parse_args()

    path = Path(args.path)

    if path.is_file():
        files = [path]
    else:
        files = list(path.glob('**/*.tex'))

    modified = 0
    for f in sorted(files):
        if 'preamble' in f.name or 'main' in f.name:
            continue

        if process_file(f, args.dry_run):
            print(f"{'Would modify' if args.dry_run else 'Modified'}: {f}")
            modified += 1

    print(f"\n{'Would modify' if args.dry_run else 'Modified'} {modified} files")


if __name__ == '__main__':
    main()
