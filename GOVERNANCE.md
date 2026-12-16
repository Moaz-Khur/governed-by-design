# Governance

How *Governed by Design* is run: who decides what, how a chapter becomes verified, how a new volume is added, and how an edition is cut.

The series is published by Esploro Group Press. Editorial decisions are made in the open, in issues and pull requests on this repository.

## Roles

| Role | Who | Responsibilities |
|---|---|---|
| **Series editor** | Named in `contributors.yml` with role `series-editor`. Currently Dipankar Sarkar. | Owns the series as a whole: its structure, style and licensing; appoints jurisdiction editors; accepts or declines new volumes; cuts editions. Final say when consensus fails. |
| **Jurisdiction editor** | One per volume, recorded as `jurisdiction_editor` in `series.yml` and with role `jurisdiction-editor` in `contributors.yml`. A practitioner in that jurisdiction. | Looks after the accuracy of one volume. Finds verifiers and reviewers, triages issues for the volume, decides when a chapter's status changes, and signs off chapters as verified. Until a volume has one, the series editor acts. |
| **Chapter lead** | Assigned per chapter in the chapter's tracking issue. Usually the author or a regular contributor. | Keeps one chapter current: responds to verification reports and errata, makes or reviews the edits, keeps the chapter's ledger (`verification/<volume>/<chapter>.yml`) up to date. |
| **Reviewers** | Anyone who checks a chapter: verifiers, practitioner reviewers and technical reviewers. | Check the text against primary sources (verifiers), against practice (practitioner reviewers) or against engineering reality and the code (technical reviewers), and report what they find. |

Anyone can hold more than one role. Roles are recorded in `contributors.yml` so they are credited.

**Appointing a jurisdiction editor.** A candidate volunteers through the issue form. The series editor checks relevant experience, normally asks the candidate to verify or review at least one chapter first, and announces the appointment in the issue. A jurisdiction editor may step down at any time by saying so in an issue. The series editor may reassign the role if it has been inactive for six months.

**Conflicts of interest.** A reviewer who has a commercial interest in something a chapter discusses (for example, a vendor whose product it names) should say so in their report. They may still report errors, but they do not count as one of the two independent verifiers for that chapter.

## How a chapter becomes verified

Each chapter has a ledger file, `verification/<volume>/<chapter>.yml`, described in [verification/README.md](verification/README.md). Its `status` moves through these states:

```
unverified ──> in-review ──> verified
     ^                          │
     └──── needs-update <───────┘  (law changes, or an error is found)
```

**unverified.** The default. The chapter has been written and its ledger lists its sources and the claims to check, but no independent reviewer has signed it off.

**in-review.** Set by the chapter lead or jurisdiction editor when at least one verification report has been received and accepted. Findings are being worked through.

**verified.** Set only by the jurisdiction editor (or the series editor where there is none), and only when all of these hold:

1. **Two independent verifiers** have each checked the chapter and are recorded in `verified_by`. Independent means: neither wrote the chapter text they are checking, they did the check separately, and they do not work in the same team.
2. **At least one of them is a practitioner in that jurisdiction**, recorded with role `practitioner-reviewer`: someone who works, or has recently worked, in a relevant function (compliance, risk, legal, audit or similar) under that jurisdiction's rules.
3. **Every source in the ledger has been checked** by at least one of the verifiers: it is the current version, the URL works, and the chapter describes it accurately.
4. **Every claim in `claims_to_check`** has been confirmed, corrected in the text, or removed from the text.
5. **No open issues** remain on the ledger (`open_issues` is empty).

`scripts/verification.py` (run by `make status` and in CI) enforces points 1, 2 and 5 mechanically and checks that sources are listed. Points 3 and 4 depend on the verifiers' reports, which are linked from the pull request that sets the status.

**needs-update.** Set when the law or guidance a chapter relies on changes, or when an error is confirmed in a verified chapter. The chapter goes back through review. Its earlier verifiers stay in `verified_by` with their dates, so readers can see what was checked and when.

The `law_as_at` date in each ledger records the date the law was last checked. Verification is against the law as at that date.

## Proposing a new volume

The series grows by jurisdiction. The structure is explained in [SERIES.md](SERIES.md).

1. **Proposal.** Anyone opens a *New jurisdiction volume proposal* issue. If it has support, a pull request adds `proposals/<id>.md` and a `status: proposed` entry in `series.yml`. A proposal covers: the jurisdiction and its regulators; the primary sources a governance book would rest on; how the rules differ from the existing volumes; what the annexes to *Architecture & Strategy* and *Implementation & Operations* would need to cover; and who could edit and verify it.
2. **Acceptance.** The series editor accepts a proposal when it has a credible scope and **a jurisdiction editor has been found**. Acceptance moves the volume to `status: outline` and records the jurisdiction editor.
3. **Outline.** The jurisdiction editor and contributors agree a chapter outline, using [`latex/_template/`](latex/_template/) as the skeleton, and create the ledger files with their sources.
4. **Draft, review, verify.** The volume moves to `draft` when every chapter has text, to `in-review` when chapters are being verified, and to `verified` when every chapter is verified under the rule above.
5. **Published.** A volume becomes `published` when an edition of it is cut (below).

A proposal may be closed without acceptance if no editor comes forward. It can be reopened later.

## Cutting an edition

An edition is a fixed, citable version of a volume: for example "UK Banking, first edition, law as at June 2027". Draft builds from `main` are not editions.

1. **Decide.** The series editor and the volume's jurisdiction editor agree to cut an edition and choose its "law as at" date. Normally every chapter in the volume is `verified`; where it is not, the edition says which chapters are not, on its copyright page.
2. **Freeze credits.** Run `make credits`. The acknowledgements printed in the edition are generated from `contributors.yml` and the ledgers' `verified_by` entries at that commit, and they are not changed afterwards. Contributions made after the freeze are credited in the next edition.
3. **Update the edition line** in `latex/common/preamble.tex` (`\editionline`), for example from "Draft edition, law as at December 2026" to the edition's name and date.
4. **Check.** CI must be green: PDFs build, ledgers validate, credits are up to date.
5. **Record.** The edition is added to the volume's `editions` list in `series.yml` (name, law-as-at date and the commit it was built from) and announced in an issue. Publishing the edition, in print, as an ebook or online, is done by Esploro Group Press under the publication grant in [CONTRIBUTING.md](CONTRIBUTING.md#sign-off-and-publication-grant).

## Changing these rules

Changes to this document are made by pull request and need the series editor's approval. Changes that affect contributors' rights (the licences, the sign-off or the publication grant) apply only to contributions made after the change.
