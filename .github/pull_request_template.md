## What this changes

<!-- One or two sentences. Link the issue it closes, e.g. "Closes #12". -->

## Type

- [ ] Book text (`latex/`)
- [ ] Verification ledger (`verification/`)
- [ ] Code (`code/`, `scripts/`, `web/`)
- [ ] Infrastructure or docs

## Checklist

- [ ] Every commit is signed off (`git commit -s`). By signing off I certify the [DCO 1.1](https://developercertificate.org/) and grant Esploro Group Press the publication licence described in [CONTRIBUTING.md](https://github.com/esploro-group/governed-by-design/blob/main/CONTRIBUTING.md#sign-off-and-publication-grant).
- [ ] Contributing is consistent with my employer's policy on outside activities, and this PR contains nothing confidential to my employer or its clients.
- [ ] Regulatory claims I added or changed cite a primary source with a URL, and anything I was unsure of is in the chapter's `claims_to_check`.
- [ ] If I changed a chapter, I updated its ledger (`verification/<volume>/<chapter>.yml`): sources, claims, `law_as_at`, and `status` back to `needs-update` if the change undoes an earlier check.
- [ ] If I changed code that a chapter quotes, the listing in the chapter is updated too (or I say below that it needs updating).
- [ ] I added myself to `contributors.yml` (or a ledger's `verified_by`) and ran `make credits`, or I am happy for a maintainer to do it.
- [ ] `make check` passes, and the affected book still builds (`make governance`, `architecture` or `implementation`).

## How you want to be credited

<!-- Name, or a role descriptor such as "a compliance officer at a UK bank". Leave blank to be credited by your GitHub name. -->

## Notes for reviewers

<!-- Anything a reviewer should know, including co-authors (add a Co-authored-by: trailer to the commit for each). -->
