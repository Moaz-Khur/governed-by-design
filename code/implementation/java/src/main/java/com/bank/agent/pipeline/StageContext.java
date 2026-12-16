package com.bank.agent.pipeline;

import com.bank.agent.core.AgentRequest;
import com.bank.agent.core.AgentResponse;

import java.util.HashMap;
import java.util.Map;

/**
 * Mutable context passed through pipeline stages.
 * Reference: Implementation & Operations, IMP-4 (Declarative Pipeline DSL)
 */
public class StageContext {

    private final AgentRequest originalRequest;
    private String currentInput;
    private AgentResponse response;
    private final Map<String, Object> attributes;
    private String responsePrefix;

    public StageContext(AgentRequest request) {
        this.originalRequest = request;
        this.currentInput = request.message();
        this.attributes = new HashMap<>();
        this.responsePrefix = "";
    }

    public AgentRequest getOriginalRequest() {
        return originalRequest;
    }

    public String getSessionId() {
        return originalRequest.sessionId();
    }

    public String getCustomerId() {
        return originalRequest.customerId();
    }

    public String getInput() {
        return currentInput;
    }

    public void setInput(String input) {
        this.currentInput = input;
    }

    public AgentResponse getResponse() {
        if (response == null) {
            return AgentResponse.error("No response generated");
        }
        if (!responsePrefix.isEmpty()) {
            return response.withMessage(responsePrefix + response.message());
        }
        return response;
    }

    public void setResponse(AgentResponse response) {
        this.response = response;
    }

    public void addResponsePrefix(String prefix) {
        this.responsePrefix = prefix;
    }

    @SuppressWarnings("unchecked")
    public <T> T getAttribute(String key) {
        return (T) attributes.get(key);
    }

    public void setAttribute(String key, Object value) {
        attributes.put(key, value);
    }

    public boolean hasAttribute(String key) {
        return attributes.containsKey(key);
    }
}
