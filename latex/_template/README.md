# Skeleton for a new volume

Copy this directory to start a new jurisdiction volume. The structure is explained in [SERIES.md](../../SERIES.md) and the acceptance process in [GOVERNANCE.md](../../GOVERNANCE.md#proposing-a-new-volume).

```
_template/
├── governance/                 the volume's Governance & Risk book
│   ├── main.tex
│   └── chapters/GOV-1.tex      chapter skeleton: copy for GOV-2, GOV-3, ...
└── annex/                      annex to Architecture & Strategy or Implementation & Operations
    ├── main.tex
    └── chapters/ARC-XX-1.tex   annex chapter skeleton
```

## Starting a volume

Replace `xx` with the volume id from `series.yml` (for example `eu`) and the names with your jurisdiction.

```bash
mkdir -p latex/vol-xx
cp -r latex/_template/governance latex/vol-xx/governance
cp -r latex/_template/annex      latex/vol-xx/architecture-annex
cp -r latex/_template/annex      latex/vol-xx/implementation-annex
```

Then:

1. In each `main.tex`, fill in the `\renewcommand` lines marked `TODO`: the volume name, the series title, the edition line and, for an annex, which book it belongs to (*Architecture & Strategy* or *Implementation & Operations*) and its chapter prefix (`ARC-XX` or `IMP-XX`, with your volume id in capitals in place of `XX`).
2. Rename and copy the chapter skeletons: `GOV-1.tex`, `GOV-2.tex`, ... for the governance book; `ARC-XX-1.tex`, ... and `IMP-XX-1.tex`, ... for the annexes (for the EU volume, `ARC-EU-1.tex` and `IMP-EU-1.tex`). Update the `\input` lines in `main.tex`.
3. Create a ledger for every chapter at `verification/xx/<chapter>.yml` (see [verification/README.md](../../verification/README.md)) and list the primary sources before writing the text.
4. Add the books to the volume's entry in `series.yml`, with `prefix: GOV` for the governance book and `prefix: ARC-XX` and `prefix: IMP-XX` for the annexes.
5. Build:

```bash
cd latex/vol-xx/governance
latexmk -r ../../common/latexmkrc main.tex
# or, without a local TeX installation:
docker run --rm -v "$PWD/../../..":/w -w /w/latex/vol-xx/governance texlive/texlive:latest \
  latexmk -r ../../common/latexmkrc main.tex
```

6. Run `make check` from the repository root.

## Rules for new volumes

- Write from that jurisdiction's primary sources: legislation, regulator rules, supervisory statements and official guidance, each with a URL. Do not adapt UK text by swapping names.
- Keep the annexes short. They cover only where the jurisdiction's rules change the architecture or the implementation described in the core *Architecture & Strategy* and *Implementation & Operations* books, and they cite the core chapter they modify.
- Record anything you are not sure of in the ledger's `claims_to_check`.
