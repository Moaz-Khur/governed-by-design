package com.bank.agent.regulus;

import com.google.adk.agents.BaseAgent;
import com.google.adk.agents.CallbackContext;
import com.google.adk.models.LlmRequest;
import com.google.adk.models.LlmResponse;
import com.google.adk.plugins.BasePlugin;
import com.google.adk.tools.BaseTool;
import com.google.adk.tools.ToolContext;
import com.google.genai.types.Content;
import com.google.genai.types.Part;
import group.esploro.regulus.adk.plugins.AuditSink;
import group.esploro.regulus.adk.plugins.KillSwitchStore;
import group.esploro.regulus.adk.plugins.ModelRegistry;
import group.esploro.regulus.adk.plugins.RegulusModelRiskPlugin.Tier;
import group.esploro.regulus.observability.audit.AuditEvent;
import group.esploro.regulus.observability.audit.AuditEvent.EventType;
import group.esploro.regulus.observability.audit.AuditEvent.Outcome;
import group.esploro.regulus.observability.audit.integrity.AuditChain;
import group.esploro.regulus.observability.audit.integrity.SealedAuditEvent;
import io.reactivex.rxjava3.core.Maybe;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

/**
 * SKETCH. One ADK plugin that applies regulus's controls to the payment agent.
 *
 * <p>Why this class exists: regulus 0.2 ships six ADK plugins, but none of them
 * overrides an ADK callback yet (regulus issue #4), so registering them with a
 * {@code Runner} changes nothing. This plugin overrides the ADK 1.2.0 callbacks
 * itself and calls regulus's working building blocks from them:
 *
 * <ul>
 *   <li>kill switch (IMP-10, GOV-5): {@link KillSwitchStore}, checked in
 *       {@code beforeAgentCallback} and {@code beforeToolCallback}. Activation is
 *       one operator; deactivation needs a second, distinct operator.</li>
 *   <li>model-risk tiering (GOV-4): {@link ModelRegistry} and
 *       {@link Tier}, checked in {@code beforeModelCallback}. Only models whose
 *       registered tier is in the agent's approved set may be called; every call
 *       records the model id and tier as evidence.</li>
 *   <li>audit trail (IMP-16): regulus {@link AuditEvent}s sealed into a
 *       SHA-256 hash chain ({@link AuditChain}) and sent to an {@link AuditSink}.</li>
 * </ul>
 *
 * <p>When regulus's own plugins are wired to ADK callbacks, this class should
 * shrink to a list of those plugins.
 */
public final class RegulusGovernancePlugin extends BasePlugin {

    public static final String GLOBAL = "global";

    private final KillSwitchStore killSwitch;
    private final ModelRegistry models;
    private final Set<Tier> approvedTiers;
    private final AuditChain chain;
    private final AuditSink sink;
    private final List<String> profileIds;
    private final List<SealedAuditEvent> sealed = Collections.synchronizedList(new ArrayList<>());

    public RegulusGovernancePlugin(KillSwitchStore killSwitch, ModelRegistry models, Set<Tier> approvedTiers,
                                   AuditChain chain, AuditSink sink, List<String> profileIds) {
        super("bank-regulus-governance");
        this.killSwitch = killSwitch;
        this.models = models;
        this.approvedTiers = Set.copyOf(approvedTiers);
        this.chain = chain;
        this.sink = sink;
        this.profileIds = List.copyOf(profileIds);
    }

    // ------------------------------------------------------------------
    // Decisions: plain methods, so they can be tested without an ADK run
    // ------------------------------------------------------------------

    /** The scope that stops this agent or tool, if any (checked broadest first). */
    public Optional<String> killSwitchScope(String agentName, String toolName) {
        for (String scope : List.of(GLOBAL, "agent:" + agentName, toolName == null ? "" : "tool:" + toolName)) {
            if (!scope.isEmpty() && killSwitch.isActive(scope)) {
                return Optional.of(scope);
            }
        }
        return Optional.empty();
    }

    /** Null if the model may be used; otherwise the reason it may not. */
    public String modelRefusal(String modelId) {
        Tier tier = models.tierOf(modelId);
        return approvedTiers.contains(tier) ? null
                : "model " + modelId + " has risk tier " + tier + "; this agent is approved for " + approvedTiers;
    }

    // ------------------------------------------------------------------
    // Kill-switch operations (operators, not the model)
    // ------------------------------------------------------------------

    public void activate(String scope, String operator, String reason) {
        killSwitch.activate(scope, operator, reason);
        record(EventType.KILL_SWITCH_ACTIVATED, operator, null, null, "kill_switch.activate", scope,
                Outcome.SUCCESS, reason, Map.of());
    }

    /** Returns true if applied at once; false if a second operator must confirm. */
    public boolean requestDeactivate(String scope, String operator, String reason) {
        boolean applied = killSwitch.requestDeactivate(scope, operator, reason);
        record(applied ? EventType.KILL_SWITCH_DEACTIVATED : EventType.POLICY_EVALUATION, operator, null, null,
                "kill_switch.request_deactivate", scope, applied ? Outcome.SUCCESS : Outcome.PARTIAL, reason,
                Map.of("awaiting_second_operator", !applied));
        return applied;
    }

    public void confirmDeactivate(String scope, String operator) {
        killSwitch.confirmDeactivate(scope, operator); // throws if the same operator confirms
        record(EventType.KILL_SWITCH_DEACTIVATED, operator, null, null, "kill_switch.confirm_deactivate", scope,
                Outcome.SUCCESS, "second operator confirmed", Map.of());
    }

    // ------------------------------------------------------------------
    // ADK 1.2.0 callbacks
    // ------------------------------------------------------------------

    @Override
    public Maybe<Content> beforeAgentCallback(BaseAgent agent, CallbackContext ctx) {
        Optional<String> scope = killSwitchScope(agent.name(), null);
        if (scope.isEmpty()) {
            return Maybe.empty();
        }
        record(EventType.AGENT_INVOCATION, ctx.userId(), agent.name(), ctx.invocationId(), "agent.invoke",
                agent.name(), Outcome.BLOCKED, "kill switch active: " + scope.get(), Map.of());
        return Maybe.just(Content.fromParts(Part.fromText(
                "This service is not available right now. Please try again later or contact us.")));
    }

    @Override
    public Maybe<LlmResponse> beforeModelCallback(CallbackContext ctx, LlmRequest.Builder request) {
        String modelId = request.build().model().orElse("unknown");
        String refusal = modelRefusal(modelId);
        Map<String, Object> evidence = Map.of("model_id", modelId, "model_risk_tier", models.tierOf(modelId).name());
        record(EventType.LLM_CALL, ctx.userId(), ctx.agentName(), ctx.invocationId(), "model.call", modelId,
                refusal == null ? Outcome.SUCCESS : Outcome.BLOCKED, refusal == null ? "allowed" : refusal, evidence);
        if (refusal == null) {
            return Maybe.empty();
        }
        return Maybe.just(LlmResponse.builder()
                .content(Content.fromParts(Part.fromText("This service is not available right now.")))
                .build());
    }

    @Override
    public Maybe<Map<String, Object>> beforeToolCallback(BaseTool tool, Map<String, Object> args, ToolContext ctx) {
        Optional<String> scope = killSwitchScope(ctx.agentName(), tool.name());
        if (scope.isEmpty()) {
            return Maybe.empty();
        }
        record(EventType.TOOL_EXECUTION, ctx.userId(), ctx.agentName(), ctx.invocationId(), tool.name(),
                tool.name(), Outcome.BLOCKED, "kill switch active: " + scope.get(), redact(args));
        return Maybe.just(Map.of("status", "UNAVAILABLE", "message", "Payments are paused. Nothing was sent."));
    }

    @Override
    public Maybe<Map<String, Object>> afterToolCallback(BaseTool tool, Map<String, Object> args, ToolContext ctx,
                                                        Map<String, Object> result) {
        Map<String, Object> details = new LinkedHashMap<>(redact(args));
        details.put("result_status", String.valueOf(result.get("status")));
        record(EventType.TOOL_EXECUTION, ctx.userId(), ctx.agentName(), ctx.invocationId(), tool.name(),
                tool.name(), Outcome.SUCCESS, "tool completed", details);
        return Maybe.empty();
    }

    @Override
    public Maybe<Map<String, Object>> onToolErrorCallback(BaseTool tool, Map<String, Object> args, ToolContext ctx,
                                                          Throwable error) {
        record(EventType.ERROR, ctx.userId(), ctx.agentName(), ctx.invocationId(), tool.name(), tool.name(),
                Outcome.FAILURE, error.getClass().getSimpleName(), redact(args));
        return Maybe.empty();
    }

    // ------------------------------------------------------------------
    // Audit
    // ------------------------------------------------------------------

    public List<SealedAuditEvent> sealedEvents() {
        synchronized (sealed) {
            return List.copyOf(sealed);
        }
    }

    public boolean verifyChain() {
        return chain.verify(sealedEvents());
    }

    SealedAuditEvent record(EventType type, String userId, String agentId, String correlationId, String operation,
                            String resource, Outcome outcome, String message, Map<String, Object> details) {
        AuditEvent event = AuditEvent.builder()
                .eventId(UUID.randomUUID().toString())
                .type(type)
                .timestamp(Instant.now())
                .correlationId(correlationId)
                .userId(userId)
                .agentId(agentId)
                .operation(operation)
                .resource(resource)
                .outcome(outcome)
                .message(message)
                .details(details)
                .metadata(Map.of("compliance_profiles", String.join(",", profileIds)))
                .build();
        SealedAuditEvent s;
        synchronized (sealed) {
            s = chain.append(event);
            sealed.add(s);
        }
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("chain_index", s.chainIndex());
        out.put("previous_event_hash", s.previousEventHash());
        out.put("event_hash", s.eventHash());
        out.put("type", type.name());
        out.put("outcome", outcome.name());
        out.put("operation", operation);
        out.put("resource", resource);
        out.put("message", message);
        out.put("details", details);
        sink.emit(out);
        return s;
    }

    /** Keep account identifiers out of the audit payload except the last four characters. */
    static Map<String, Object> redact(Map<String, Object> args) {
        Map<String, Object> out = new LinkedHashMap<>();
        args.forEach((k, v) -> {
            String s = String.valueOf(v);
            out.put(k, k.endsWith("account") || k.endsWith("account_id")
                    ? "****" + s.substring(Math.max(0, s.length() - 4)) : s);
        });
        return out;
    }
}
