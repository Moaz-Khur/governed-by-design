# Implementation & Operations: companion code

Runnable code for *Implementation & Operations*. See
[`../README.md`](../README.md) for the one-page check commands.

```
implementation/
├── config/jurisdictions/uk.yaml   # jurisdiction profile: the only place UK values live
├── python/                        # FastAPI services, safety, routing, agents, MCP server
├── java/                          # Spring Boot platform: pipeline, policy client, kill switch
├── policies/                      # OPA/Rego v1 policies + tests
├── kubernetes/                    # Kustomize base + overlays/uk
├── monitoring/                    # Prometheus scrape config + alert rules
├── ci-cd/                         # example GitHub Actions workflow
├── integrations/                  # optional: Esploro's open-source tools (closegate, regulus)
└── docker-compose.yml             # local stack (no API key needed)
```

## Jurisdiction as configuration

Rules that differ by jurisdiction (data-residency regions, retention
periods, human-review and step-up thresholds, payment limits, PII
identifiers, customer contact placeholders) are in
`config/jurisdictions/<id>.yaml`. The UK file is the worked example. Each
value is tagged `regulation` (with its source) or `firm-policy` (an example
risk-appetite choice for a fictional bank).

The same file is read by:
- Python: `governance/jurisdiction.py` (`JURISDICTION=uk`);
- Java: `JurisdictionProperties` via `spring.config.import`;
- OPA: loaded as `data.jurisdiction`;
- Kubernetes: mounted as a ConfigMap by `kubernetes/overlays/uk`.

To add a jurisdiction, copy `uk.yaml`, change the values and cite sources.
No code changes should be needed; if one is, that is a bug worth an issue.

## Quick start

```bash
docker compose up --build
curl -s localhost:8000/health
curl -s -X POST localhost:8000/api/v1/policy/tool-call -H 'content-type: application/json' \
  -d '{"tool":"transfer_funds","args":{"to_account":"X","amount":20000},
       "customer_id":"C1","customer_segment":"business","authenticated":true}'
```

## What runs and what does not

| Component | Runs offline | Needs |
|-----------|--------------|-------|
| Python safety, PII regex fallback, routing, tool policy, FastAPI app | Yes, tested | `requirements.txt` |
| Python LLM gateway | Tested with a fake client | `DEFAULT_MODEL` + provider key for real calls |
| Python MCP server (SDK v2) | Yes, tested in-process | `mcp` (in `requirements.txt`) |
| Python LangGraph orchestrator | Tested with a fake model | `requirements-ml.txt` |
| Presidio PII detection, toxicity model | Not in CI | `requirements-ml.txt`, spaCy model, model download |
| Java pipeline, sanitiser, kill switch, policy client, tools | Yes, tested | JDK 21 |
| Java LangChain4j agent and gateway | App starts without it | `LLM_MODEL`, `LLM_API_KEY` |
| OPA policies | Yes, tested | OPA 1.x |
| Kubernetes manifests, Prometheus rules | Validated, not deployed | a cluster |

## Optional integrations

[`integrations/`](integrations/README.md) shows where Esploro's open-source
tools fit the platform. Esploro publishes both these tools and the books.
The platform does not need any of them, and each pattern has a third-party
alternative (OPA or Cedar for the policy gate; OpenTelemetry plus a log store
for audit).

- [`integrations/closegate/`](integrations/closegate/README.md): the payment
  (IMP-21) and KYC (IMP-22) tools behind closegate's policy gate, covering
  segregation of duties, materiality, human sign-off, tiers, and audit rows
  that quote the rule. Runs and is tested offline in CI. To run it:
  `docker compose --profile closegate up --build closegate-mcp`.
- [`integrations/regulus/`](integrations/regulus/README.md): a **sketch** of
  regulus controls (kill switch, model-risk tiering, hash-chained audit) on a
  Google ADK (Java) payment agent. regulus is not on Maven Central yet, so it is not
  built in CI.

## What is a sketch

These parts compile but have not been run end to end. Treat them as
sketches until someone verifies them (see the issues):

- **RAG services** (`python/rag/retriever.py` `RAGService`, Java
  `rag/RAGService.java`): need a vector store, an embedding model and an
  API key; only the rank-fusion function is tested.
- **Kill switch state** is in memory, so it is correct for one instance
  only. `KillSwitchController` has **no authentication**.
- **MCP server** uses a fixed demo customer; real deployments must take
  identity from the transport's authentication.
- **Cost and budget alerts** in IMP-19 need cost metrics the code does not
  export.
- **Deployment workflows** (image push, canary, approvals) in IMP-17 and the
  runbooks in IMP-20 are templates, not code here.
- **Spring Boot 3.5** open-source support ended on 30 June 2026. The code
  stays on 3.5 because LangChain4j's Spring integration targets it; moving
  to Spring Boot 4 is an open task.

Earlier versions of this README listed `privacy/`, `evaluation/`,
`tests/adversarial/`, Grafana dashboards and deploy workflows. They were
never written and have been removed from the listings.
