# Companion code

Code for the *Governed by Design* series.

```
code/
├── book-a/      # Book A (Governance & Risk): templates and checklists, no runnable code
└── book-c/      # Book C (Implementation & Operations): runnable companion code
```

## Book C at a glance

| Part | Stack | Chapters | Status |
|------|-------|----------|--------|
| `book-c/config/jurisdictions/` | YAML profile (UK example) | C5, C9, C10, C21 | Runs; read by Python, Java and OPA |
| `book-c/python/` | Python 3.12, FastAPI, LiteLLM, LangGraph, MCP SDK v2 | C6–C9, C11–C14, C16 | Runs; 59 offline tests |
| `book-c/java/` | Java 21, Spring Boot 3.5, LangChain4j 1.x | C3–C7, C10, C13, C14, C21 | Builds; 22 tests |
| `book-c/policies/` | OPA 1.x, Rego v1 | C5, C21 | Runs; 15 policy tests |
| `book-c/kubernetes/` | Kustomize base + UK overlay | C18 | Validated with kubeconform |
| `book-c/monitoring/` | Prometheus rules | C16, C19 | Validated with promtool |
| `book-c/ci-cd/` | GitHub Actions example | C17 | Template |

Everything above runs **without API keys**. Parts that need a model, a
database or extra downloads are marked as such in each README, and the
parts that are sketches rather than working code are listed in
[`book-c/README.md`](book-c/README.md#what-is-a-sketch).

## Checks

From `code/book-c`:

```bash
# Python (3.11+)
cd python && pip install -r requirements-dev.txt && ruff check . && pytest -q && cd ..
python -m compileall -q python

# Java 21 (or: docker run --rm -v "$PWD":/w -w /w/java gradle:jdk21 gradle build)
cd java && ./gradlew build && cd ..

# Policies
docker run --rm -v "$PWD":/w -w /w openpolicyagent/opa:latest \
  test policies config/jurisdictions/uk.yaml -v

# Kubernetes manifests
kubectl kustomize kubernetes/overlays/uk \
  | docker run --rm -i ghcr.io/yannh/kubeconform:latest -strict -summary

# Prometheus rules
docker run --rm -v "$PWD/monitoring/prometheus:/p" --entrypoint promtool \
  prom/prometheus:latest check rules /p/rules/agent-alerts.yml
```

## How the book refers to this code

Every listing in Book C starts with a comment. `Fragment; runnable
version: code/book-c/<path>` means a working version of the same idea is in
that file (the listing may be shortened). `Fragment: illustrative, not
compiled.` means there is no runnable counterpart.

## Not production code

This is teaching code for a fictional bank. It has demo data, no real
authentication on admin endpoints, and example thresholds. Nothing here is
legal or regulatory advice. Contributions are welcome: see the repository's
contributing guide.

## Licence

Code in `code/` is licensed under the Apache License 2.0 (see the
repository root). The book text is licensed separately.
