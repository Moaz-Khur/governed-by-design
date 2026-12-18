"""Tests for scripts/latex-to-content.py, the LaTeX to web reader converter.

Run with: python3 -m unittest discover -s scripts/tests
"""

import importlib.util
import unittest
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parent.parent / "latex-to-content.py"
_spec = importlib.util.spec_from_file_location("latex_to_content", _SCRIPT)
latex_to_content = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(latex_to_content)


def convert(body: str) -> str:
    converter = latex_to_content.LatexToMarkdownConverter()
    info = latex_to_content.ChapterInfo(book="implementation", chapter_num=1, title="T")
    markdown = converter.convert(body, info)
    return markdown.split("---\n", 2)[2]  # drop the front matter


class QuoteRuleTest(unittest.TestCase):
    def test_code_fences_survive(self):
        # Issue #165: the quote rule turned ``` into "` and broke every code block.
        out = convert(
            "Intro.\n\\begin{lstlisting}[language=Python]\nx = 1\n\\end{lstlisting}\n"
            "Middle.\n\\begin{verbatim}\npublic class A {}\n\\end{verbatim}\n"
        )
        fences = [line for line in out.splitlines() if line.startswith("```")]
        self.assertEqual(fences, ["```", "```", "```java", "```"])
        self.assertNotIn('"`', out)

    def test_quotes_inside_code_are_kept(self):
        out = convert("\\begin{verbatim}\nname = ''\nquote = ``x''\n\\end{verbatim}\n")
        self.assertIn("name = ''", out)
        self.assertIn("quote = ``x''", out)

    def test_inline_code_is_not_quoted(self):
        out = convert("Pass \\texttt{''} as the default.\n")
        self.assertIn("Pass `''` as the default.", out)

    def test_prose_quotes_are_still_converted(self):
        out = convert("He said ``approve it'' and left.\n")
        self.assertIn('He said "approve it" and left.', out)

    def test_prose_quotes_next_to_inline_code(self):
        out = convert("Set \\texttt{mode} to ``strict''.\n")
        self.assertIn('Set `mode` to "strict".', out)


if __name__ == "__main__":
    unittest.main()
