package com.bank.agent.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

/**
 * LLM provider settings. Model ids are configuration: pick a current id from
 * your provider's model list.
 * Reference: Implementation & Operations, IMP-6
 */
@ConfigurationProperties(prefix = "llm")
public record LlmProperties(
    String provider,
    String model,
    String apiKey,
    Duration timeout,
    Double temperature,
    Integer maxTokens
) {
    public boolean configured() {
        return apiKey != null && !apiKey.isBlank() && model != null && !model.isBlank();
    }
}
