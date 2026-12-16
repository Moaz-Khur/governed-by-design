# CI/CD

Chapter: **IMP-17** (CI/CD Pipeline Implementation).

`ci.yml` is an example GitHub Actions workflow that builds and tests all of
the *Implementation & Operations* companion code. Every job runs offline with no secrets:

| Job | What it runs |
|-----|--------------|
| `python` | `ruff check`, `compileall`, `pytest` (offline, fakes only) |
| `java` | `./gradlew build` (compile + JUnit) |
| `policies` | `opa check --strict` and `opa test` with the UK profile |
| `manifests` | `kubectl kustomize` + kubeconform; `promtool check rules` |

It is a template. This repository's own CI lives in `.github/workflows/`.

Deployment workflows (image build and push, staged rollout, approvals) are
shown in IMP-17 as fragments only. They are not included here because they
depend on your registry, cluster and approval process.

Never give workflows triggered by pull requests from forks access to model
provider API keys.
