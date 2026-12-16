# Governed by Design

**AI agents in regulated financial services, written in the open and checked by practitioners.**

*Governed by Design* is a book series published by **Esploro Group Press**, the publishing imprint of [Esploro Group](https://www.esploro.group). The first volume covers UK banking in three books: governance and risk, architecture and strategy, and implementation and operations. Further volumes will cover other jurisdictions (see [SERIES.md](SERIES.md)).

The books are written in LaTeX, built to PDF, and also published through a companion web reader. Compliance officers, model-risk managers, lawyers, risk and audit staff and bank engineers are invited to check the chapters against primary sources and to say where the text does not match how things work in practice. Everyone who does is credited in the book.

## Status

**Draft. Verification in progress.**

Every chapter is written, but no chapter has yet been verified against its primary sources by independent reviewers. Read the text as a draft: it may contain errors of law, of fact, or of practice. The law and guidance described are as at December 2026.

Each chapter has a verification ledger in [`verification/`](verification/README.md) listing the primary sources it relies on and the specific claims a reviewer should check. To see where each chapter stands:

```bash
make status        # table in the terminal
make status-md     # the same as Markdown
```

## The series

The UK Banking volume has three books. Each can be read on its own and points to the others for depth.

| Book | Who it is for | What it covers |
|------|---------------|----------------|
| ***Governance & Risk*** (15 chapters) | Boards, chief executives, chief risk officers, compliance, internal audit | How existing UK regulation (PRA SS1/23, PS21/3, SS2/21, the Consumer Duty, UK GDPR, SM&CR) applies to AI agents; control frameworks; evidence; case studies |
| ***Architecture & Strategy*** (19 chapters) | CTOs, CIOs, enterprise architects, technical programme managers | Platform architecture that makes governance enforceable: policy enforcement, privacy, kill switches, MCP and A2A integration, observability, deployment, cost |
| ***Implementation & Operations*** (23 chapters, plus [`code/implementation`](code/implementation)) | Software, ML and platform engineers | Worked code and configuration for the *Architecture & Strategy* architecture: policy enforcement, LLM integration, safety classifiers, testing, CI/CD, Kubernetes, monitoring, runbooks |

<details>
<summary>Chapter lists</summary>

***Governance & Risk*.** GOV-1 AI Agents Meet Banking Reality; GOV-2 The UK Regulatory Landscape; GOV-3 The Governance-First Philosophy; GOV-4 Model Risk Management (SS1/23); GOV-5 Operational Resilience (PS21/3); GOV-6 Outsourcing & Third-Party Risk (SS2/21); GOV-7 Privacy & Data Protection (UK GDPR); GOV-8 Consumer Duty Implementation; GOV-9 Control Framework for AI Agents; GOV-10 Observability as Audit Evidence; GOV-11 Monitoring for Risk; GOV-12 Case Study: Payment Agent Governance; GOV-13 Case Study: KYC Agent Governance; GOV-14 Lessons for Governance Teams; GOV-15 The Regulatory Road Ahead.

***Architecture & Strategy*.** ARC-1 The Business Case for AI Agents; ARC-2 Legacy Estates & Integration Strategy; ARC-3 Governance as Architectural Constraint; ARC-4 System Architecture Overview; ARC-5 Policy Enforcement Architecture; ARC-6 The Hybrid Java/Python Architecture; ARC-7 Privacy Architecture; ARC-8 Resilience & Kill Switch Architecture; ARC-9 MCP & A2A Integration Strategy; ARC-10 Client-Side & Edge Architecture; ARC-11 Observability Architecture; ARC-12 Deployment Architecture; ARC-13 Cost Management & Economics; ARC-14 Scaling Architecture; ARC-15 Monitoring & Alerting Architecture; ARC-16 Case Study: Payment Agent Architecture; ARC-17 Case Study: KYC Agent Architecture; ARC-18 Lessons for Technical Leaders; ARC-19 Technology Roadmap.

***Implementation & Operations*.** IMP-1 Developer Introduction; IMP-2 Architecture for Developers; IMP-3 Spring Boot Starters; IMP-4 Declarative Pipeline DSL; IMP-5 Policy Enforcement Implementation; IMP-6 LLM Integration Patterns; IMP-7 Adversarial Defence Implementation; IMP-8 Safety Models & Classifiers; IMP-9 Privacy Implementation; IMP-10 Kill Switches & Circuit Breakers; IMP-11 MCP & A2A Implementation; IMP-12 Model Routing Implementation; IMP-13 RAG Implementation; IMP-14 Client-Side Implementation; IMP-15 Testing Strategies; IMP-16 Observability Implementation; IMP-17 CI/CD Pipeline Implementation; IMP-18 Kubernetes Deployment; IMP-19 Monitoring Implementation; IMP-20 Operational Runbooks; IMP-21 Building a Payment Agent; IMP-22 Building a KYC Agent; IMP-23 Developer Lessons.

</details>

The code in `code/` is teaching material that illustrates the text. It is not a product. Review and test it before relying on it.

## How to read it

### PDF

Every push to `main` builds the three PDFs in CI. Open the latest successful run of the **Build PDFs** workflow under the repository's Actions tab and download the `pdfs` artifact. PDFs are not committed to the repository.

To build them yourself you need either a TeX Live installation (with `latexmk`) or docker:

```bash
make all       # all three books
make governance    # one book (or architecture, implementation)
```

The PDFs are written to `build/governed-by-design-governance-and-risk.pdf`, `build/governed-by-design-architecture-and-strategy.pdf` and `build/governed-by-design-implementation-and-operations.pdf`. Without a local TeX installation the build script uses the `texlive/texlive` docker image. See [BUILD.md](BUILD.md).

### Web reader

`web/` is a Nuxt companion reader with search, a glossary, quizzes and exercises. It is generated from the same LaTeX source:

```bash
cd web
npm ci
npm run build:content   # convert latex/ to web content and build the search index
npm run dev             # http://localhost:3000
```

## Contributing

The most useful contribution is checking a chapter against the primary sources it cites. You do not need to know git or LaTeX to do that: open a **Chapter verification report** issue, fill in the form, and a maintainer makes the change with you credited as co-author.

Ways to help, in rough order of value:

- **Verify a chapter** against primary sources (legislation, regulator rules and supervisory statements).
- **Practitioner review**: does the chapter match how this works in a real bank or insurer?
- **Errata**: report a mistake of any size.
- **Code fixes** to `code/`, `scripts/` or `web/`.
- **New case studies.**
- **Become a jurisdiction editor**, or **propose a new jurisdiction volume**.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for each route, the sign-off you give with a contribution, and how anonymous credit works. Practitioners should check their employer's policy on outside activities before contributing. [GOVERNANCE.md](GOVERNANCE.md) explains roles and how a chapter becomes verified. Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Credits

Credit is given in the book itself, not only in the git history.

- **Who is credited.** Everyone whose contribution is accepted: authors, editors, verifiers, practitioner and technical reviewers, and contributors of code, errata, illustration and translation.
- **Where.** An Acknowledgements chapter in the front matter of every book, grouped by role, and a contributors page in the web reader. Chapters that have been verified list their verifiers by name under "Verified by".
- **How.** Credits come from [`contributors.yml`](contributors.yml) and from the `verified_by` entries in each chapter's verification ledger. `make credits` regenerates `latex/common/acknowledgements.tex` and `web/data/contributors.json` from them. CI fails if the generated files are stale.
- **By name or anonymously.** You can be credited by name (with your affiliation, if you want it shown) or by a role descriptor such as "a model-risk lead at a UK bank". Contributors' views are their own and not their employer's.
- **Frozen at release.** When an edition is cut, the credits at that moment are printed into it. Later contributions are credited in the next edition. See [GOVERNANCE.md](GOVERNANCE.md#cutting-an-edition).

## Licensing

| What | Licence |
|------|---------|
| Book text and LaTeX (`latex/`), verification ledgers, proposals, documentation, and web reader content | [CC BY-NC-SA 4.0](LICENSE) |
| Code: `code/`, `scripts/`, and the `web/` application source | [Apache-2.0](LICENSE-CODE) |

Contributors keep the copyright in their contributions. By signing off a commit (DCO 1.1) a contributor also grants Esploro Group Press a licence to publish the contribution in any edition of the series, including paid print and ebook editions, with credit. The exact text is in [CONTRIBUTING.md](CONTRIBUTING.md#sign-off-and-publication-grant).

## Repository layout

```
governed-by-design/
├── latex/
│   ├── common/            # preamble, glossary, front matter, generated acknowledgements
│   ├── governance/        # Governance & Risk: main.tex and chapters/ (GOV-1.tex ...)
│   ├── architecture/      # Architecture & Strategy (ARC-1.tex ...)
│   ├── implementation/    # Implementation & Operations (IMP-1.tex ...)
│   └── _template/         # skeleton for a new volume
├── code/                  # example code (governance templates, implementation platform)
├── verification/          # per-chapter verification ledgers and their schema
├── proposals/             # proposals for new jurisdiction volumes
├── web/                   # Nuxt companion reader
├── scripts/               # build, conversion, credits and verification tools
├── series.yml             # volumes and books in the series
├── contributors.yml       # everyone credited
└── .github/               # issue forms, PR template, CI
```

## Contact

Open an issue for anything about the books. For something you would rather not raise in public, such as a contribution you want credited anonymously, contact Esploro Group through [www.esploro.group](https://www.esploro.group) and the series editor will reply privately.
