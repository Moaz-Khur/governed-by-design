package com.bank.agent.core;

import java.util.List;
import java.util.Map;

/**
 * Agent request object.
 * Reference: Implementation & Operations, IMP-2 (Architecture for Developers)
 */
public record AgentRequest(
    String sessionId,
    String customerId,
    String message,
    List<ConversationTurn> conversationHistory,
    Map<String, Object> metadata
) {
    public static Builder builder() {
        return new Builder();
    }

    public static class Builder {
        private String sessionId;
        private String customerId;
        private String message;
        private List<ConversationTurn> conversationHistory = List.of();
        private Map<String, Object> metadata = Map.of();

        public Builder sessionId(String sessionId) {
            this.sessionId = sessionId;
            return this;
        }

        public Builder customerId(String customerId) {
            this.customerId = customerId;
            return this;
        }

        public Builder message(String message) {
            this.message = message;
            return this;
        }

        public Builder conversationHistory(List<ConversationTurn> history) {
            this.conversationHistory = history;
            return this;
        }

        public Builder metadata(Map<String, Object> metadata) {
            this.metadata = metadata;
            return this;
        }

        public AgentRequest build() {
            return new AgentRequest(sessionId, customerId, message, conversationHistory, metadata);
        }
    }

    public record ConversationTurn(String role, String content) {}
}
