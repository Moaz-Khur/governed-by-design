#!/usr/bin/env python3
"""
Comprehensive LaTeX cleanup script.
Converts verbose pandoc output to clean LaTeX.
"""

import re
import sys
from pathlib import Path


def convert_longtable_to_tabular(content: str) -> str:
    """Convert verbose longtable to simple tabular."""

    # Pattern for longtable with p{} column specs
    pattern = re.compile(
        r'\\begin\{longtable\}\[\]\{@\{\}\s*\n'
        r'((?:[ \t]*>.*?@\{\}\})\s*\n)'
        r'\\toprule\\noalign\{\}\s*\n'
        r'(.*?)'  # Everything until \end{longtable}
        r'\\end\{longtable\}',
        re.DOTALL
    )

    def process_table(match):
        col_spec_block = match.group(1)
        table_content = match.group(2)

        # Extract column widths
        widths = re.findall(r'\\real\{([0-9.]+)\}', col_spec_block)
        num_cols = len(widths) if widths else col_spec_block.count('arraybackslash')

        if widths:
            col_spec = ''.join([f'p{{{float(w):.2f}\\textwidth}}' for w in widths])
        else:
            col_spec = 'l' * max(num_cols, 2)

        # Clean table content
        # Remove \endhead, \endlastfoot, \noalign{}
        table_content = re.sub(r'\\midrule\\noalign\{\}\s*\n\\endhead\s*\n', '', table_content)
        table_content = re.sub(r'\\bottomrule\\noalign\{\}\s*\n\\endlastfoot\s*\n', '', table_content)
        table_content = re.sub(r'\\noalign\{\}', '', table_content)

        # Remove minipage wrappers from headers
        table_content = re.sub(
            r'\\begin\{minipage\}\[b\]\{\\linewidth\}\\raggedright\s*\n?([^\\]*?)\n?\\end\{minipage\}',
            r'\1',
            table_content
        )

        # Get header line (first line before \\)
        lines = table_content.strip().split('\n')

        # Find where header ends (first \\ that's not inside content)
        header_parts = []
        body_parts = []
        in_header = True
        current_line = ""

        for line in lines:
            current_line += line + "\n"
            if '\\\\' in line and in_header:
                header_parts.append(current_line.strip())
                in_header = False
                current_line = ""
            elif not in_header:
                body_parts.append(line)

        header = header_parts[0] if header_parts else ""
        body = '\n'.join(body_parts).strip()

        # Build clean tabular
        result = f'\\begin{{tabular}}{{{col_spec}}}\n'
        result += '\\toprule\n'
        if header:
            result += header + '\n'
        result += '\\midrule\n'
        if body:
            result += body + '\n'
        result += '\\bottomrule\n'
        result += '\\end{tabular}'

        return result

    return pattern.sub(process_table, content)


def convert_simple_longtable(content: str) -> str:
    """Convert simple longtable (e.g., @{}ll@{}) to tabular."""

    pattern = re.compile(
        r'\\begin\{longtable\}\[\]\{@\{\}([a-z]+)@\{\}\}\s*\n'
        r'\\toprule\\noalign\{\}\s*\n'
        r'(.*?)\s*\\\\\s*\n'  # Header
        r'\\midrule\\noalign\{\}\s*\n'
        r'\\endhead\s*\n'
        r'\\bottomrule\\noalign\{\}\s*\n'
        r'\\endlastfoot\s*\n'
        r'(.*?)'  # Body
        r'\\end\{longtable\}',
        re.DOTALL
    )

    def process_simple(match):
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

    return pattern.sub(process_simple, content)


def clean_list_formatting(content: str) -> str:
    """Clean up list item formatting."""
    # \item followed by newline and indented content -> same line
    content = re.sub(r'\\item\n\s+([^\n]+)', r'\\item \1', content)
    return content


def fix_inline_lists(content: str) -> str:
    """Fix inline bullet/numbered lists."""

    lines = content.split('\n')
    result = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Check for inline itemize pattern: text} - Item - Item - Item
        if re.search(r'\}\s*-\s+[A-Z].*-\s+[A-Z]', line):
            # Collect full paragraph
            para = [line]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].startswith('\\'):
                para.append(lines[j])
                j += 1

            full = ' '.join(para)
            if full.count(' - ') >= 2:
                # Split into intro and items
                match = re.match(r'^(.*?)\s*-\s+', full)
                if match:
                    intro = match.group(1).strip()
                    rest = full[match.end()-1:].strip()
                    items = [x.strip() for x in re.split(r'\s+-\s+', rest) if x.strip()]

                    if items:
                        result.append(intro)
                        result.append('')
                        result.append('\\begin{itemize}')
                        for item in items:
                            result.append(f'\\item {item}')
                        result.append('\\end{itemize}')
                        i = j
                        continue

        # Check for inline enumerate pattern: text} 1. Item 2. Item
        if re.search(r'\}\s*1\.\s+.*2\.\s+', line):
            para = [line]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].startswith('\\'):
                para.append(lines[j])
                j += 1

            full = ' '.join(para)
            match = re.match(r'^(.*?)\s*1\.\s+', full)
            if match:
                intro = match.group(1).strip()
                rest = full[match.end():].strip()
                items = [x.strip() for x in re.split(r'\s+\d+\.\s+', rest) if x.strip()]

                if items:
                    result.append(intro)
                    result.append('')
                    result.append('\\begin{enumerate}')
                    for item in items:
                        result.append(f'\\item {item}')
                    result.append('\\end{enumerate}')
                    i = j
                    continue

        result.append(line)
        i += 1

    return '\n'.join(result)


def fix_textgreater(content: str) -> str:
    """Fix \textgreater{} blockquotes."""

    # Pattern: text: \textgreater{} "quote"
    pattern = re.compile(
        r'(.*?):\s*\\textgreater\{\}\s*``(.*?)\'\'',
        re.DOTALL
    )

    def replace_quote(match):
        intro = match.group(1).strip()
        quote = match.group(2).strip()
        return f'{intro}:\n\\begin{{quote}}\n``{quote}\'\'\n\\end{{quote}}'

    return pattern.sub(replace_quote, content)


def process_file(filepath: Path) -> bool:
    """Process a single file with all cleanups."""
    content = filepath.read_text()
    original = content

    # Apply all cleanups
    content = convert_longtable_to_tabular(content)
    content = convert_simple_longtable(content)
    content = clean_list_formatting(content)
    content = fix_inline_lists(content)
    content = fix_textgreater(content)

    if content != original:
        filepath.write_text(content)
        return True
    return False


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('latex')

    if path.is_file():
        files = [path]
    else:
        files = list(path.glob('**/*.tex'))

    # Skip already-cleaned files (GOV-1, GOV-2)
    skip = {'GOV-1.tex', 'GOV-2.tex'}

    modified = 0
    for f in sorted(files):
        if f.name in skip or 'preamble' in f.name or 'main' in f.name:
            continue
        try:
            if process_file(f):
                print(f"Modified: {f}")
                modified += 1
        except Exception as e:
            print(f"Error processing {f}: {e}")

    print(f"\nModified {modified} files")


if __name__ == '__main__':
    main()
