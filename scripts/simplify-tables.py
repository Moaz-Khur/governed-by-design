#!/usr/bin/env python3
"""
Convert verbose pandoc longtable format to simple tabular format.
"""

import re
import sys
from pathlib import Path


def simplify_longtable(content: str) -> str:
    """Convert longtable to simpler tabular format."""

    # Pattern to match a complete longtable environment
    longtable_pattern = re.compile(
        r'\\begin\{longtable\}\[\]\{@\{\}\s*\n'
        r'((?:.*?>\\arraybackslash\}p\{.*?\}\s*\n?)+)'  # Column specs
        r'.*?@\{\}\}\s*\n'
        r'\\toprule\\noalign\{\}\s*\n'
        r'(.*?)\s*\\\\\s*\n'  # Header row
        r'\\midrule\\noalign\{\}\s*\n'
        r'\\endhead\s*\n'
        r'\\bottomrule\\noalign\{\}\s*\n'
        r'\\endlastfoot\s*\n'
        r'(.*?)'  # Body rows
        r'\\end\{longtable\}',
        re.DOTALL
    )

    def replace_table(match):
        col_specs = match.group(1)
        header = match.group(2)
        body = match.group(3)

        # Count columns by counting p{...} specs
        num_cols = col_specs.count('arraybackslash}p{')

        # Extract column widths and simplify
        widths = re.findall(r'\\real\{([0-9.]+)\}', col_specs)
        if widths:
            # Convert to proportional widths
            col_spec = ''.join([f'p{{{float(w):.2f}\\textwidth}}' for w in widths])
        else:
            # Default to equal widths
            col_spec = 'l' * num_cols

        # Clean header - remove minipage wrappers
        header = re.sub(r'\\begin\{minipage\}\[b\]\{\\linewidth\}\\raggedright\s*', '', header)
        header = re.sub(r'\s*\\end\{minipage\}', '', header)
        header = header.strip()

        # Clean body rows
        body = body.strip()

        # Build simple tabular
        result = f'\\begin{{tabular}}{{{col_spec}}}\n'
        result += '\\toprule\n'
        result += f'{header} \\\\\n'
        result += '\\midrule\n'
        result += body
        if not body.rstrip().endswith('\\\\'):
            result += ' \\\\\n'
        else:
            result += '\n'
        result += '\\bottomrule\n'
        result += '\\end{tabular}'

        return result

    # First try the complex pattern
    new_content = longtable_pattern.sub(replace_table, content)

    # Also handle simpler longtable format: \begin{longtable}[]{@{}ll@{}}
    simple_pattern = re.compile(
        r'\\begin\{longtable\}\[\]\{@\{\}([l]+)@\{\}\}\s*\n'
        r'\\toprule\\noalign\{\}\s*\n'
        r'(.*?)\s*\\\\\s*\n'  # Header row
        r'\\midrule\\noalign\{\}\s*\n'
        r'\\endhead\s*\n'
        r'\\bottomrule\\noalign\{\}\s*\n'
        r'\\endlastfoot\s*\n'
        r'(.*?)'  # Body rows
        r'\\end\{longtable\}',
        re.DOTALL
    )

    def replace_simple_table(match):
        col_spec = match.group(1)
        header = match.group(2).strip()
        body = match.group(3).strip()

        result = f'\\begin{{tabular}}{{{col_spec}}}\n'
        result += '\\toprule\n'
        result += f'{header} \\\\\n'
        result += '\\midrule\n'
        result += body
        if not body.rstrip().endswith('\\\\'):
            result += ' \\\\\n'
        else:
            result += '\n'
        result += '\\bottomrule\n'
        result += '\\end{tabular}'

        return result

    new_content = simple_pattern.sub(replace_simple_table, new_content)

    return new_content


def process_file(filepath: Path) -> bool:
    """Process a single file."""
    content = filepath.read_text()
    original = content

    new_content = simplify_longtable(content)

    if new_content != original:
        filepath.write_text(new_content)
        return True
    return False


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('latex')

    if path.is_file():
        files = [path]
    else:
        files = list(path.glob('**/*.tex'))

    modified = 0
    for f in sorted(files):
        if 'preamble' in f.name or 'main' in f.name:
            continue
        if process_file(f):
            print(f"Modified: {f}")
            modified += 1

    print(f"\nModified {modified} files")


if __name__ == '__main__':
    main()
