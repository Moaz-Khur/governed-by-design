# Makefile for the Governed by Design book series (Esploro Group Press)
# LaTeX is the source of truth.

PYTHON ?= python3

.PHONY: all book-a book-b book-c markdown credits credits-check status status-md verify check clean help

# Default target
all:
	@./scripts/build-books.sh all

# Individual books
book-a:
	@./scripts/build-books.sh book-a

book-b:
	@./scripts/build-books.sh book-b

book-c:
	@./scripts/build-books.sh book-c

# Generate Markdown from LaTeX (for documentation)
markdown:
	@./scripts/build-books.sh markdown

# Regenerate latex/common/acknowledgements.tex and web/data/contributors.json
credits:
	@$(PYTHON) scripts/credits.py

# Fail if the generated credits are out of date (used by CI)
credits-check:
	@$(PYTHON) scripts/credits.py --check

# Validate the verification ledger and print the status table
status:
	@$(PYTHON) scripts/verification.py

# Same, as a Markdown STATUS section
status-md:
	@$(PYTHON) scripts/verification.py --markdown

# Validate only
verify:
	@$(PYTHON) scripts/verification.py --quiet

# Everything CI checks except the PDF and web builds
check: verify credits-check

# Clean build artifacts
clean:
	@./scripts/build-books.sh clean

# Help
help:
	@echo "Governed by Design - build system"
	@echo ""
	@echo "LaTeX is the source of truth. Edit files in latex/book-*/chapters/"
	@echo ""
	@echo "Usage: make [target]"
	@echo ""
	@echo "Books:"
	@echo "  all            Build all three books (default)"
	@echo "  book-a         Build Book A: Governance & Risk"
	@echo "  book-b         Build Book B: Architecture & Strategy"
	@echo "  book-c         Build Book C: Implementation & Operations"
	@echo "  markdown       Generate Markdown from LaTeX sources (needs pandoc)"
	@echo "  clean          Remove build artifacts"
	@echo ""
	@echo "Credits and verification:"
	@echo "  credits        Regenerate acknowledgements.tex and web/data/contributors.json"
	@echo "  credits-check  Fail if the generated credits are stale"
	@echo "  status         Validate verification/ and print the status table"
	@echo "  status-md      Same, as Markdown"
	@echo "  verify         Validate verification/ only"
	@echo "  check          verify + credits-check"
	@echo ""
	@echo "Requirements:"
	@echo "  - latexmk + pdflatex (texlive), or docker (uses texlive/texlive)"
	@echo "  - python3 with pyyaml and jsonschema for credits and status"
	@echo ""
	@echo "Output: build/governed-by-design-part-{a,b,c}.pdf (not committed)"
