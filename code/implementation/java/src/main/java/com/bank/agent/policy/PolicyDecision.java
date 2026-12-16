package com.bank.agent.policy;

import java.util.List;

/**
 * Result of policy evaluation.
 * Reference: Implementation & Operations, IMP-5 (Policy Enforcement Implementation)
 */
public record PolicyDecision(
    PolicyEffect effect,
    List<String> reasons,
    List<String> obligations,
    String policyId
) {
    public enum PolicyEffect {
        ALLOW,
        DENY,
        /** Hold for human approval. */
        ESCALATE
    }

    public static PolicyDecision allow() {
        return new PolicyDecision(PolicyEffect.ALLOW, List.of(), List.of(), null);
    }

    public static PolicyDecision deny(String reason) {
        return new PolicyDecision(PolicyEffect.DENY, List.of(reason), List.of(), null);
    }

    public boolean isAllowed() {
        return effect == PolicyEffect.ALLOW;
    }

    public boolean isDenied() {
        return effect == PolicyEffect.DENY;
    }

    public String message() {
        return String.join("; ", reasons);
    }
}
