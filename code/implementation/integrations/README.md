# Integrations: Esploro's open-source tools and the reference platform

Esploro Group publishes this book series and also publishes a set of
open-source finance tools. This directory shows where some of those tools fit
the companion platform.

**The companion platform works without any of them.** Everything in
`python/`, `java/`, `policies/` and the chapters runs with open standards and
the platform's own code (OPA for policy, OpenTelemetry and a log store for
audit). Nothing here is required, and each pattern has a third-party
alternative, listed below.

| Directory | Tool | Status | Book |
|---|---|---|---|
| [`closegate/`](closegate/) | [closegate](https://github.com/esploro-group/closegate): policy gate and audit for finance AI agents (Python, MCP) | **Runs**. Tested offline in CI against closegate's real gate | IMP-5, IMP-11, IMP-21, IMP-22; GOV-9 |
| [`regulus/`](regulus/) | [regulus](https://github.com/esploro-group/regulus): compliance plane for Google ADK (Java) | **Sketch**. It compiles against regulus built from source, but is not in CI and not run against a model | IMP-10, IMP-16; GOV-4, GOV-5 |

```bash
# closegate: from code/implementation/integrations/closegate
pip install -r ../../python/requirements-dev.txt -r requirements.txt && pytest -q
# or, from code/implementation
docker compose --profile closegate up --build closegate-mcp
```

The regulus build steps are in [`regulus/README.md`](regulus/README.md).

## Pattern by pattern: Esploro tool and third-party alternative

| Pattern | In the platform today | Esploro tool | Third-party alternatives |
|---|---|---|---|
| Policy gate in front of agent tool calls (IMP-5, GOV-9) | OPA/Rego (`policies/`), `governance/tool_policy.py` | closegate | [Open Policy Agent](https://www.openpolicyagent.org/), which the platform already uses; [Cedar](https://www.cedarpolicy.com/) |
| Human sign-off, segregation of duties, tiered actions | `Effect.ESCALATE` in `tool_policy.py`; `PENDING_APPROVAL` in `BankingTools.java` | closegate | OPA decisions plus a workflow or case-management system for approvals; the approval features of an agent framework (for example ADK tool confirmation, LangGraph interrupts) |
| Audit trail of agent decisions (IMP-16) | structured logs and OpenTelemetry traces (`observability/`) | closegate (append-only, rule text in each row); regulus (hash-chained events) | [OpenTelemetry](https://opentelemetry.io/) (including the GenAI semantic conventions) exported to a log store with retention and immutability controls (for example WORM object storage, a SIEM) |
| Kill switch and model-risk tiering for ADK agents (IMP-10, GOV-4) | `KillSwitch.java`, `KillSwitchController.java` (Spring) | regulus | a feature-flag service or the platform's own kill switch; a model inventory in the firm's model-risk system |

## The other Esploro tools

These are not integrated here. Each paragraph says where the tool could
support a part of the books, for readers who want to look further.

**autoxgb** ([github.com/esploro-group/autoxgb](https://github.com/esploro-group/autoxgb))
is AutoML for financial tabular data built around XGBoost. It does
walk-forward validation, writes SHAP explanations and generates model cards.
For *Governance & Risk* Chapter 4 (model risk management under SS1/23), it
shows the kind of evidence a validator asks for when a conventional model sits
next to an agent, such as a fraud or credit score the agent consults. That
evidence includes documented intended use and limitations, out-of-time
performance, and feature attributions for reason codes. It does not validate
the LLM itself.

**sigc** ([github.com/esploro-group/sigc](https://github.com/esploro-group/sigc))
is a signal language and runtime for quantitative strategies. Each backtest
reports the probabilistic and deflated Sharpe ratios, a Bonferroni haircut, a
permutation p-value and a minimum track record length. Those statistics show
how to account for multiple testing when many variants of a model were tried,
which is a question model validation (GOV-4) should ask of any tuned model.
sigc's own README notes open issues in its backtester, so treat its outputs
with the care it asks for.

**bondfoundry** ([github.com/esploro-group/bondfoundry](https://github.com/esploro-group/bondfoundry))
is an AI assistant for a buy-side fixed-income desk. It has bond pricing and
risk tools behind a policy gate and a hash-chained audit log, and a mapping to
the FINOS AI Governance Framework v2.0. It is a second worked example of the
gate pattern in this directory, on a trading desk rather than a retail bank.
Its session ledger adds up notional so that splitting an order does not avoid
a threshold, which is relevant to transaction limits in GOV-9 and IMP-21. Its
FINOS mapping is one way to cross-reference a control framework (GOV-9) with
an industry catalogue.

**eventindex** ([github.com/esploro-group/eventindex](https://github.com/esploro-group/eventindex))
is an event-risk toolkit for treasury and risk teams. It models exposure to
dated events and checks hedge orders against a compliance policy. For the
books, the relevant parts are its compliance router and its audit ledger. The
router keeps per-jurisdiction rules in a policy graph, a different design
from the jurisdiction-as-configuration approach in
`config/jurisdictions/`. The ledger is append-only, sequence-numbered and
Ed25519-signed, an example of a signed audit trail (IMP-16).

## Conventions

- Integrations use only the tools' published interfaces and pin a commit,
  because none of these tools is on PyPI or Maven Central yet.
- A gap found in a tool is recorded in that integration's README and reported
  to the tool's own repository, not worked around silently.
- Code here is Apache-2.0, like the rest of `code/`.
