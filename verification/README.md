# Verification ledger

Every chapter has a ledger file here that records what the chapter relies on and who has checked it. The ledger is how the series tracks whether a chapter is verified, and it is where verifiers' credit comes from.

```
verification/
├── schema/ledger.schema.json   the format, as JSON Schema
└── <volume>/<chapter>.yml      one file per chapter, e.g. uk/GOV-4.yml
```

If you want to verify a chapter, start with [CONTRIBUTING.md](../CONTRIBUTING.md#verify-a-chapter-against-primary-sources). The rules for when a chapter counts as verified are in [GOVERNANCE.md](../GOVERNANCE.md#how-a-chapter-becomes-verified).

## File format

```yaml
chapter: GOV-4                  # must match the file name
book: governance                # governance, architecture or implementation; must match the chapter prefix (GOV, ARC, IMP)
volume: uk                      # must match the directory and a volume in series.yml
title: "Model Risk Management (SS1/23)"
law_as_at: 2026-12-16           # the date the law was last checked for this chapter
status: unverified              # unverified | in-review | verified | needs-update
sources:                        # the primary sources the chapter relies on
  - id: pra-ss1-23              # short, lower-case, unique within the file
    title: "PRA SS1/23 Model risk management principles for banks"
    url: https://www.bankofengland.co.uk/prudential-regulation/publication/2023/may/model-risk-management-principles-for-banks-ss
    version: "May 2023, effective 17 May 2024"   # optional
claims_to_check:                # specific factual or regulatory claims a verifier should check
  - "SS1/23 applies to all UK-incorporated banks and building societies with internal-model approval"
verified_by:                    # who has checked the chapter
  - github: example-login       # any of github, name or credit_as identifies the verifier
    name: Example Name
    role: practitioner-reviewer # practitioner-reviewer | technical-reviewer | verifier | jurisdiction-editor | series-editor | author
    date: 2026-12-20
    notes: "Checked all sources; claims 1-3 confirmed; claim 4 corrected in #12"
open_issues: []                 # issue numbers still open against this chapter
```

Notes:

- **Primary sources only** in `sources`: legislation, regulator rules, supervisory statements, consultation papers, official guidance and court judgments. Commentary by law firms or vendors can be useful background but does not belong here.
- **`claims_to_check`** is the most useful part for a verifier. Each item is one checkable statement taken from the chapter. Authors should add any claim they were unsure of.
- **Anonymous credit.** Use `credit_as: "A compliance officer at a UK bank"` instead of, or as well as, `name`. If `credit_as` is set, only the descriptor is printed in the book and the web reader.
- **Do not remove** earlier `verified_by` entries when a chapter changes. Add new entries with new dates. Set `status: needs-update` if the change undoes an earlier check.

## Tools

From the repository root:

```bash
make status       # validate every ledger and print a status table
make status-md    # the same, as a Markdown STATUS section
make verify       # validate only
make credits      # regenerate the acknowledgements, including "Verified by"
```

`scripts/verification.py` checks each file against the schema, checks that the file name, directory, book and volume agree, and refuses `status: verified` unless the file has at least two independent verifiers, at least one with role `practitioner-reviewer`, at least one source, and no open issues. CI runs it on every pull request.

## Licence

Ledger files are part of the book's content and are licensed under CC BY-NC-SA 4.0, like the text.
