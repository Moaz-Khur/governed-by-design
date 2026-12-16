# Skeleton for a new volume

Copy this directory to start a new jurisdiction volume. The structure is explained in [SERIES.md](../../SERIES.md) and the acceptance process in [GOVERNANCE.md](../../GOVERNANCE.md#proposing-a-new-volume).

```
_template/
├── book-a/                 governance volume (the Book A equivalent)
│   ├── main.tex
│   └── chapters/A1.tex     chapter skeleton: copy for A2, A3, ...
└── annex/                  annex to Book B or Book C
    ├── main.tex
    └── chapters/X1.tex     annex chapter skeleton
```

## Starting a volume

Replace `xx` with the volume id from `series.yml` (for example `eu`) and the names with your jurisdiction.

```bash
mkdir -p latex/vol-xx
cp -r latex/_template/book-a latex/vol-xx/book-a
cp -r latex/_template/annex  latex/vol-xx/annex-b
cp -r latex/_template/annex  latex/vol-xx/annex-c
```

Then:

1. In each `main.tex`, fill in the `\renewcommand` lines marked `TODO`: the volume name, the series title, the edition line and, for an annex, which book it belongs to (`B` or `C`) and its chapter prefix (`BX` or `CX`).
2. Rename and copy the chapter skeletons: `A1.tex`, `A2.tex`, ... for the governance volume; `BX1.tex`, ... and `CX1.tex`, ... for the annexes. Update the `\input` lines in `main.tex`.
3. Create a ledger for every chapter at `verification/xx/<chapter>.yml` (see [verification/README.md](../../verification/README.md)) and list the primary sources before writing the text.
4. Add the books to the volume's entry in `series.yml`, with `prefix: BX` and `prefix: CX` for the annexes.
5. Build:

```bash
cd latex/vol-xx/book-a
latexmk -r ../../common/latexmkrc main.tex
# or, without a local TeX installation:
docker run --rm -v "$PWD/../../..":/w -w /w/latex/vol-xx/book-a texlive/texlive:latest \
  latexmk -r ../../common/latexmkrc main.tex
```

6. Run `make check` from the repository root.

## Rules for new volumes

- Write from that jurisdiction's primary sources: legislation, regulator rules, supervisory statements and official guidance, each with a URL. Do not adapt UK text by swapping names.
- Keep the annexes short. They cover only where the jurisdiction's rules change the architecture or the implementation described in the core Books B and C, and they cite the core chapter they modify.
- Record anything you are not sure of in the ledger's `claims_to_check`.
