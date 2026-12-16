package com.bank.agent.policy;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.util.List;
import java.util.Map;

/**
 * Client for Open Policy Agent. Calls POST /v1/data/{path} and maps the
 * structured decision ({effect, reasons, obligations}) produced by
 * policies/payment/limits.rego. Any error is a deny: the engine fails closed.
 * Reference: Implementation & Operations, IMP-5 (Policy Enforcement Implementation)
 */
@Component
public class PolicyEngine {

    private static final Logger log = LoggerFactory.getLogger(PolicyEngine.class);

    private final RestClient restClient;

    public PolicyEngine(RestClient.Builder builder, @Value("${agent.policy.opa-url}") String opaUrl) {
        this.restClient = builder.baseUrl(opaUrl).build();
    }

    public PolicyDecision evaluate(PolicyContext context) {
        try {
            OpaResponse response = restClient.post()
                // Plain string, not a URI template: the path's slashes must not be encoded.
                .uri("/v1/data/" + context.policyPath())
                .body(new OpaRequest(context.toInput()))
                .retrieve()
                .body(OpaResponse.class);
            if (response == null || response.result() == null) {
                log.warn("policy_no_result path={}", context.policyPath());
                return PolicyDecision.deny("policy returned no decision");
            }
            return map(response.result(), context.policyPath());
        } catch (Exception e) {
            log.error("policy_evaluation_failed path={} error={}", context.policyPath(), e.getClass().getSimpleName());
            return PolicyDecision.deny("policy engine unavailable");
        }
    }

    @SuppressWarnings("unchecked")
    static PolicyDecision map(Map<String, Object> result, String policyId) {
        Object effect = result.get("effect");
        if (!(effect instanceof String effectName)) {
            return PolicyDecision.deny("malformed policy decision");
        }
        PolicyDecision.PolicyEffect parsed;
        try {
            parsed = PolicyDecision.PolicyEffect.valueOf(effectName.toUpperCase());
        } catch (IllegalArgumentException e) {
            return PolicyDecision.deny("unknown policy effect: " + effectName);
        }
        List<String> reasons = (List<String>) result.getOrDefault("reasons", List.of());
        List<String> obligations = (List<String>) result.getOrDefault("obligations", List.of());
        return new PolicyDecision(parsed, List.copyOf(reasons), List.copyOf(obligations), policyId);
    }

    record OpaRequest(Map<String, Object> input) {}

    record OpaResponse(Map<String, Object> result) {}
}
