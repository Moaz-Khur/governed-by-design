# Monitoring configuration

Prometheus configuration and alert rules for the *Implementation & Operations* companion code.

Chapters: **IMP-16** (Observability), **IMP-19** (Monitoring), **IMP-20** (Runbooks).

```
monitoring/
└── prometheus/
    ├── prometheus.yml           # scrape config used by docker-compose
    └── rules/
        └── agent-alerts.yml     # alert rules (validated with promtool)
```

Validate the rules:

```bash
docker run --rm -v "$PWD/monitoring/prometheus:/p" --entrypoint promtool \
  prom/prometheus:latest check rules /p/rules/agent-alerts.yml
```

## Metrics the code exports

| Metric | Source | Meaning |
|--------|--------|---------|
| `llm_requests_total{status}` | Java, Python | LLM calls by outcome |
| `llm_request_duration_seconds` | Python (histogram), Java (timer) | LLM latency |
| `agent_tool_decisions_total{tool,effect}` | Python orchestrator | Tool-call policy decisions |
| `agent_killswitch_global_active` | Java | 1 when the global kill switch is on |
| `agent_killswitch_agents_count` | Java | Agents with a per-agent kill switch on |
| `agent_security_injection_attempts_total` | Java | Injection pattern matches |
| `injection_detections_total`, `safety_checks_total` | Python | Safety classifier results |
| `resilience4j_circuitbreaker_state` | Java (Resilience4j) | Circuit breaker state |

The code does **not** export cost metrics. IMP-19's cost and budget rules
(`agent_cost_total`, `agent_budget_monthly`) are illustrative: you need to
compute cost from token counts and your contract prices first.

No Grafana dashboard is included yet (see the help-wanted issues).
