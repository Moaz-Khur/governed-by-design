# Java platform

Spring Boot platform code for *Implementation & Operations*: pipeline, policy client, input
sanitiser, kill switch and a LangChain4j agent.

| | |
|---|---|
| Java | 21 |
| Spring Boot | 3.5.16 (open-source support ended 30 June 2026; see below) |
| LangChain4j | 1.25.0 (`ChatModel`, `chat(...)`) |
| Resilience4j | 2.4.0 |
| Build | Gradle 9.9 wrapper |

## Chapters

| Package | Chapter |
|---------|---------|
| `config/` (`JurisdictionProperties`, `LlmProperties`, `AIAgentConfig`) | IMP-3, IMP-6, IMP-14 |
| `pipeline/` (`AgentPipeline`, stages) | IMP-4 |
| `policy/` (`PolicyEngine` OPA client, fails closed) | IMP-5 |
| `llm/` (`LLMGateway`, `BankingAIAgent`) | IMP-6, IMP-14, IMP-21, IMP-22 |
| `security/` (`InputSanitiser`, `KillSwitch`) | IMP-7, IMP-10 |
| `controller/` (`AgentController`, `KillSwitchController`) | IMP-10, IMP-14, IMP-20 |
| `rag/RAGService` (pgvector; sketch, off by default) | IMP-13 |
| `tools/BankingTools` (demo data, limits from config) | IMP-14, IMP-21 |

## Build and test

```bash
./gradlew build          # compile + 22 JUnit tests; no API key, database or OPA needed
# or, without a local JDK (from code/implementation):
docker run --rm -v "$PWD":/w -w /w/java gradle:jdk21 gradle build --no-daemon
```

Run from this directory so `spring.config.import` finds
`../config/jurisdictions/uk.yaml` (or set `JURISDICTION_CONFIG_DIR`).

## Run

```bash
./gradlew bootRun                                   # starts without a model
LLM_PROVIDER=anthropic LLM_MODEL=<model-id> LLM_API_KEY=... ./gradlew bootRun
```

| Endpoint | Method | Notes |
|----------|--------|-------|
| `/api/v1/agent/chat` | POST | Kill switch, then sanitiser, then agent; 503 if no model |
| `/api/v1/llm/complete` | POST | 503 if no model |
| `/api/v1/rag/query` | POST | 503 unless `rag.enabled=true` |
| `/admin/killswitch` | GET | Status |
| `/admin/killswitch/global`, `/admin/killswitch/agents/{id}` | POST / DELETE | Activate / deactivate. **No authentication in this sample.** |
| `/actuator/health`, `/actuator/prometheus` | GET | |

## Known gaps

- Spring Boot 3.5's open-source support ended on 30 June 2026 and Spring
  Boot 4.x is current. LangChain4j's Spring integration still targets 3.5,
  so the sample stays there for now; migrating is an open task.
- Kill-switch state is in memory (single instance only).
- `RAGService` compiles but has not been run against a live pgvector
  database.
- Admin endpoints need authentication and audit logging before any real use.
