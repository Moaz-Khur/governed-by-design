package com.bank.agent.core;

import java.util.Map;

/**
 * Agent response object.
 * Reference: Implementation & Operations, IMP-2 (Architecture for Developers)
 */
public record AgentResponse(
    String message,
    ResponseStatus status,
    Map<String, Object> metadata,
    boolean requiresConfirmation,
    String confirmationId
) {
    public enum ResponseStatus {
        SUCCESS,
        ERROR,
        POLICY_DENIED,
        REQUIRES_CONFIRMATION,
        ESCALATED
    }

    public static AgentResponse success(String message) {
        return new AgentResponse(message, ResponseStatus.SUCCESS, Map.of(), false, null);
    }

    public static AgentResponse error(String message) {
        return new AgentResponse(message, ResponseStatus.ERROR, Map.of(), false, null);
    }

    public static AgentResponse denied(String message) {
        return new AgentResponse(message, ResponseStatus.POLICY_DENIED, Map.of(), false, null);
    }

    public static AgentResponse requiresConfirmation(String message, String confirmationId, Map<String, Object> details) {
        return new AgentResponse(message, ResponseStatus.REQUIRES_CONFIRMATION, details, true, confirmationId);
    }

    public AgentResponse withMessage(String newMessage) {
        return new AgentResponse(newMessage, status, metadata, requiresConfirmation, confirmationId);
    }
}
