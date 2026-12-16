# OPA/Rego policies

Chapters: **IMP-5** (Policy Enforcement), **IMP-21** (Payment Agent).

Rego v1 syntax for OPA 1.x. Thresholds come from the jurisdiction profile,
loaded as `data.jurisdiction`:

```
policies/
├── agent/input.rego          # injection patterns, length and rate limits
├── agent/input_test.rego
├── payment/limits.rego       # limits, human review, obligations -> decision
└── payment/limits_test.rego
```

```bash
# from code/implementation
docker run --rm -v "$PWD":/w -w /w openpolicyagent/opa:latest \
  test policies config/jurisdictions/uk.yaml -v

docker run --rm -p 8181:8181 -v "$PWD":/w -w /w openpolicyagent/opa:latest \
  run --server --addr=0.0.0.0:8181 policies config/jurisdictions/uk.yaml

curl -s localhost:8181/v1/data/payment/limits/decision -d '{"input":{
  "action":"payment.initiate","amount":2000,"customer_segment":"retail",
  "authenticated":true,"is_new_recipient":true}}'
# {"result":{"effect":"allow","obligations":["confirm_new_payee","step_up_auth"],"reasons":[]}}
```

`decision` returns `{"effect": "allow" | "deny" | "escalate", "reasons": [...],
"obligations": [...]}`. Callers: Java `PolicyEngine` and Python
`OpaToolPolicy`. Both treat any error or missing result as a deny.
