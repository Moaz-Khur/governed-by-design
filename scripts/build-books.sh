#!/bin/bash
# Build script for Governed by Design book series
# LaTeX is the source of truth - compiles PDFs and optionally generates Markdown

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BUILD_DIR="$PROJECT_ROOT/build"
LATEX_DIR="$PROJECT_ROOT/latex"
DOCS_DIR="$PROJECT_ROOT/docs/markdown"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# How to run latexmk: natively if pdflatex is installed, otherwise in the
# texlive/texlive docker image. Force docker with TEXLIVE_DOCKER=1.
TEXLIVE_IMAGE="${TEXLIVE_IMAGE:-texlive/texlive:latest}"
USE_DOCKER="${TEXLIVE_DOCKER:-}"

check_pdf_dependencies() {
    log_info "Checking PDF build dependencies..."
    if [ -z "$USE_DOCKER" ] && command -v latexmk &> /dev/null && command -v pdflatex &> /dev/null; then
        log_info "Using local TeX installation"
        USE_DOCKER=""
        return
    fi
    if command -v docker &> /dev/null; then
        log_info "Using docker image $TEXLIVE_IMAGE"
        USE_DOCKER=1
        return
    fi
    log_error "Need either latexmk + pdflatex (texlive) or docker"
    echo ""
    echo "Install with:"
    echo "  Ubuntu/Debian: sudo apt-get install texlive-full latexmk"
    echo "  macOS: brew install --cask mactex"
    echo "  or install docker and re-run (uses $TEXLIVE_IMAGE)"
    exit 1
}

run_latexmk() {
    local book_dir="$1"
    if [ -n "$USE_DOCKER" ]; then
        docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp \
            -v "$PROJECT_ROOT":/w -w "/w/latex/$(basename "$book_dir")" \
            "$TEXLIVE_IMAGE" latexmk -r ../common/latexmkrc main.tex
    else
        (cd "$book_dir" && latexmk -r ../common/latexmkrc main.tex)
    fi
}

# Check dependencies for Markdown generation
check_markdown_dependencies() {
    if ! command -v pandoc &> /dev/null; then
        log_error "pandoc is required for Markdown generation"
        echo ""
        echo "Install with:"
        echo "  Ubuntu/Debian: sudo apt-get install pandoc"
        echo "  macOS: brew install pandoc"
        exit 1
    fi
}

# The books: slug (directory under latex/), and the title used in the PDF name.
BOOKS="governance architecture implementation"

book_title() {
    case "$1" in
        governance)     echo "Governance & Risk" ;;
        architecture)   echo "Architecture & Strategy" ;;
        implementation) echo "Implementation & Operations" ;;
    esac
}

pdf_name() {
    case "$1" in
        governance)     echo "governed-by-design-governance-and-risk" ;;
        architecture)   echo "governed-by-design-architecture-and-strategy" ;;
        implementation) echo "governed-by-design-implementation-and-operations" ;;
    esac
}

# Compile a book to PDF. Fails (non-zero) if LaTeX reports an error.
compile_book() {
    local book="$1"
    local book_dir="$LATEX_DIR/$book"
    local output_name
    output_name="$(pdf_name "$book")"
    local log="$BUILD_DIR/${book}.build.log"

    log_info "Compiling $(book_title "$book")..."
    if run_latexmk "$book_dir" > "$log" 2>&1; then
        cp "$book_dir/main.pdf" "$BUILD_DIR/${output_name}.pdf"
        log_info "  Created: build/${output_name}.pdf"
    else
        log_error "  $(book_title "$book") failed. Last lines of $log:"
        tail -n 30 "$log"
        return 1
    fi
}

# Generate Markdown from LaTeX for a book
generate_markdown() {
    local book="$1"
    local source_dir="$LATEX_DIR/$book/chapters"
    local target_dir="$DOCS_DIR/$book"

    log_info "Generating Markdown for $(book_title "$book")..."

    mkdir -p "$target_dir"

    for tex_file in "$source_dir"/*.tex; do
        if [ -f "$tex_file" ]; then
            local basename=$(basename "$tex_file" .tex)
            local md_file="$target_dir/${basename}.md"
            log_info "  Converting $basename..."
            pandoc "$tex_file" \
                -f latex \
                -t gfm \
                --wrap=none \
                -o "$md_file" 2>/dev/null || log_warn "  Failed to convert $basename"
        fi
    done
}

# Clean build artifacts
clean() {
    log_info "Cleaning build artifacts..."
    for book in $BOOKS; do
        (cd "$LATEX_DIR/$book" && rm -f main.aux main.log main.toc main.out main.lof main.lot \
            main.idx main.ind main.ilg main.glo main.gls main.glg main.acn main.acr main.alg \
            main.ist main.bbl main.bcf main.blg main.run.xml main.fls main.fdb_latexmk main.glsdefs)
    done
    rm -f "$BUILD_DIR"/*.build.log
    log_info "Clean complete"
}

# Build all books
build_all() {
    check_pdf_dependencies

    mkdir -p "$BUILD_DIR"

    local failed=0
    for book in $BOOKS; do
        compile_book "$book" || failed=1
    done
    [ "$failed" -eq 0 ] || { log_error "One or more books failed to build"; exit 1; }

    log_info "Build complete!"
    echo ""
    echo "Output files:"
    ls -la "$BUILD_DIR"/*.pdf 2>/dev/null || echo "  No PDFs generated"
}

# Build a single book
build_single() {
    local book="$1"

    check_pdf_dependencies

    mkdir -p "$BUILD_DIR"

    compile_book "$book" || exit 1

    log_info "Build complete!"
}

# Generate all Markdown
generate_all_markdown() {
    check_markdown_dependencies

    mkdir -p "$DOCS_DIR"

    for book in $BOOKS; do
        generate_markdown "$book"
    done

    log_info "Markdown generation complete!"
    echo ""
    echo "Output directory: $DOCS_DIR"
}

# Show usage
usage() {
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  all         Build all three books (default)"
    echo "  governance      Build only Governance & Risk"
    echo "  architecture    Build only Architecture & Strategy"
    echo "  implementation  Build only Implementation & Operations"
    echo "  markdown    Generate Markdown from LaTeX sources"
    echo "  clean       Remove build artifacts"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0              # Build all books"
    echo "  $0 governance   # Build only Governance & Risk"
    echo "  $0 markdown     # Generate Markdown for documentation"
}

# Main
case "${1:-all}" in
    all)
        build_all
        ;;
    governance|architecture|implementation)
        build_single "$1"
        ;;
    markdown)
        generate_all_markdown
        ;;
    clean)
        clean
        rm -rf "$BUILD_DIR"/*.pdf
        for book in $BOOKS; do rm -f "$LATEX_DIR/$book/main.pdf"; done
        rm -rf "$DOCS_DIR"
        log_info "Full clean complete"
        ;;
    help|--help|-h)
        usage
        ;;
    *)
        log_error "Unknown command: $1"
        usage
        exit 1
        ;;
esac
