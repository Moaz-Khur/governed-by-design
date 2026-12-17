# regulus with a Google ADK payment agent (sketch)

**Status: SKETCH.** It is not built in CI and has not been run end to end
against a model.

- regulus is not published to Maven Central yet (regulus issue #6). It has to
  be built from source first.
- At the commit below, regulus's own ADK plugins did not hook into ADK
  callbacks (regulus issue #4). That issue was closed on 16 December 2026:
  regulus now builds against ADK 2.0 and its plugins register with an ADK
  `Runner`. This sketch has not yet been updated to use them.

On 16 December 2026 the code compiled, its unit tests passed and the offline
demo ran. That was against regulus commit
[`6c1b506`](https://github.com/esploro-group/regulus/tree/6c1b506b8d4d2aa28408db8cf1634bf91ba473a3)
(`0.2.0-SNAPSHOT`, built with `publishToMavenLocal`) and Google ADK for Java
1.2.0, the version regulus pins. The online path (`GOOGLE_API_KEY` set) has
not been run.

[regulus](https://github.com/esploro-group/regulus) is an open-source
compliance layer for Google ADK (Java), published by Esploro Group. The
companion platform does not need it. The platform's own kill switch
(`java/.../security/KillSwitch.java`), policy engine and audit logging are the
reference implementation.

## What the sketch does

`PaymentTools` holds the IMP-21 payment tools (`getAccountBalance`,
`transferFunds`) as ADK function tools. They behave like
`java/.../tools/BankingTools.java`, and transfers above the human-review
threshold are held.

`RegulusGovernancePlugin` is one ADK `BasePlugin`. It overrides ADK 1.2.0's
callbacks and, from them, calls regulus building blocks that work today:

| Control | regulus API used | ADK callback | Book |
|---|---|---|---|
| Kill switch: global, per agent and per tool. One operator switches it on; turning it off needs a second, different operator | `KillSwitchStore`, `InMemoryKillSwitchStore` | `beforeAgentCallback`, `beforeToolCallback` | IMP-10; GOV-5 (fallback and recovery), GOV-9 (system controls) |
| Model-risk tiering. Only models in the firm's inventory with a tier approved for this agent may be called; each call records the model id and tier | `ModelRegistry.of`, `RegulusModelRiskPlugin.Tier` | `beforeModelCallback` | GOV-4 (SS1/23 Principle 1, identification and classification; Principle 5, risk mitigants) |
| Audit trail. Every model call, tool call, block and kill-switch action becomes a regulus `AuditEvent`, sealed into a SHA-256 hash chain and sent to a sink | `AuditEvent.builder`, `HashChainAuditChain`, `AuditChain.verify`, `AuditSink` | `afterToolCallback`, `onToolErrorCallback` and the above | IMP-16 (audit trail) |
| Control evidence. The app prints the regulus control bindings it relies on, from the `pra-ss1-23`, `fca-sysc` and `uk-gdpr` profiles | `ComplianceProfiles.byId`, `ControlBinding` | none | GOV-4, GOV-5 |

When regulus's plugins hook into ADK (regulus #4), most of
`RegulusGovernancePlugin` should become a list of those plugins passed to the
`Runner`.

## Build and run (from source)

You need JDK 21 and git, or Docker.

```bash
# 1. Build regulus and put it in ~/.m2 (regulus's own quickstart)
git clone https://github.com/esploro-group/regulus.git && cd regulus
git checkout 6c1b506b8d4d2aa28408db8cf1634bf91ba473a3   # the commit the sketch was checked against
./gradlew --no-daemon publishToMavenLocal -x test -x javadoc
cd -

# 2. From code/implementation/integrations/regulus, using the companion Gradle wrapper
../../java/gradlew --no-daemon build          # compiles and runs the unit tests
../../java/gradlew --no-daemon run            # offline: controls + evidence, no model call
GOOGLE_API_KEY=... ../../java/gradlew --no-daemon run --args="What is the balance of ACC-CURRENT-1?"
```

The offline run prints the regulus control bindings. It shows that
`gemini-2.5-flash` and an unknown model are refused while `gemini-2.5-pro` is
allowed. It then pauses `transferFunds`, releases it with two operators, and
prints the hash-chained audit events and `audit chain verifies: true`.

## Gaps found in regulus (for its maintainers)

- **The plugins do not run in ADK** (#4). That is why this sketch has its own
  plugin.
- **Not on Maven Central** (#6). Building from source works and took a few
  minutes.
- **Unknown models default to the lowest tier.** `ModelRegistry.of` returns
  `EXPERIMENTAL` for any model it does not know, and `EXPERIMENTAL` is first in
  the `Tier` enum. Under the documented rule ("reject models whose tier is
  higher than the tenant's allowance"), an unregistered model would pass. The
  sketch avoids this with an allow-set of tiers. The registry cannot tell
  "unknown" from "registered as EXPERIMENTAL".
- **Kill-switch store.** `KillSwitchStore` records who switched it on and why,
  but has no method to read that back, so the evidence has to come from the
  audit trail. Operators are free strings with no authorisation check. The
  separate `regulus-ai-kill-switch` module has identity-gated dual control,
  so regulus has two kill-switch APIs.
- **Audit schema versus profile.** The `pra-ss1-23` profile requires audit
  fields `model_version` and `validation_status` and `SIGNED` immutability.
  `AuditEvent` has no typed fields for these, and the chain does not sign yet
  (#23).
- **Citations to check.** The `pra-ss1-23` bindings cite "SS1/23 §2" to "§6"
  (for example, tiering as §3 and kill switch as §6). SS1/23 is set out as five
  principles, and model risk classification is Principle 1. regulus already
  has its citations under domain review (#14, #15).
- **Heavy dependencies.** `regulus-ai-observability` brings in Spring Boot,
  Actuator and AOP as `api` dependencies, even for a plain ADK app.

Licence: Apache-2.0, like the rest of `code/`. regulus is MIT.
