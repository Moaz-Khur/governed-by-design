package com.bank.agent.policy;

import java.util.HashMap;
import java.util.Map;

/**
 * Input for one policy evaluation.
 * Reference: Implementation & Operations, IMP-5 (Policy Enforcement Implementation)
 *
 * Put only the facts the policy needs in here: OPA decision logs record the
 * input, so anything added ends up in the audit trail.
 */
public final class PolicyContext {

    private final String action;
    private final String subject;
    private final Map<String, Object> data;
    private final String policyPath;

    private PolicyContext(Builder builder) {
        this.action = builder.action;
        this.subject = builder.subject;
        this.data = Map.copyOf(builder.data);
        this.policyPath = builder.policyPath;
    }

    public String action() {
        return action;
    }

    public String subject() {
        return subject;
    }

    public Map<String, Object> data() {
        return data;
    }

    /** OPA data path, e.g. "payment/limits/decision". */
    public String policyPath() {
        return policyPath;
    }

    public Map<String, Object> toInput() {
        Map<String, Object> input = new HashMap<>(data);
        input.put("action", action);
        input.put("customer_id", subject);
        return input;
    }

    public static Builder builder() {
        return new Builder();
    }

    public static final class Builder {
        private String action;
        private String subject;
        private final Map<String, Object> data = new HashMap<>();
        private String policyPath = "payment/limits/decision";

        public Builder action(String action) {
            this.action = action;
            return this;
        }

        public Builder subject(String subject) {
            this.subject = subject;
            return this;
        }

        public Builder data(Map<String, Object> values) {
            this.data.putAll(values);
            return this;
        }

        public Builder addData(String key, Object value) {
            this.data.put(key, value);
            return this;
        }

        public Builder policyPath(String policyPath) {
            this.policyPath = policyPath;
            return this;
        }

        public PolicyContext build() {
            return new PolicyContext(this);
        }
    }
}
