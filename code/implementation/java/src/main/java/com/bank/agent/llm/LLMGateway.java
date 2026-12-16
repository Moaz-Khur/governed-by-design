package com.bank.agent.llm;

import com.bank.agent.config.LlmProperties;
import dev.langchain4j.data.message.ChatMessage;
import dev.langchain4j.data.message.SystemMessage;
import dev.langchain4j.data.message.UserMessage;
import dev.langchain4j.model.chat.ChatModel;
import dev.langchain4j.model.chat.request.ChatRequest;
import dev.langchain4j.model.chat.response.ChatResponse;
import dev.langchain4j.model.output.TokenUsage;
import io.github.resilience4j.circuitbreaker.annotation.CircuitBreaker;
import io.github.resilience4j.ratelimiter.annotation.RateLimiter;
import io.github.resilience4j.retry.annotation.Retry;
import io.micrometer.core.instrument.MeterRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

/**
 * Single entry point for direct model calls, with Resilience4j protection
 * and Micrometer metrics.
 * Reference: Implementation & Operations, IMP-6 (LLM Integration Patterns)
 */
@Service
public class LLMGateway {

    private static final Logger log = LoggerFactory.getLogger(LLMGateway.class);

    private final ObjectProvider<ChatModel> chatModel;
    private final LlmProperties properties;
    private final MeterRegistry meterRegistry;

    public LLMGateway(ObjectProvider<ChatModel> chatModel, LlmProperties properties, MeterRegistry meterRegistry) {
        this.chatModel = chatModel;
        this.properties = properties;
        this.meterRegistry = meterRegistry;
    }

    public boolean available() {
        return chatModel.getIfAvailable() != null;
    }

    @CircuitBreaker(name = "llm", fallbackMethod = "completeFallback")
    @Retry(name = "llm")
    @RateLimiter(name = "llm")
    public LLMResponse complete(LLMRequest request) {
        ChatModel model = chatModel.getIfAvailable();
        if (model == null) {
            throw new ModelNotConfiguredException();
        }
        String modelName = properties.model();
        ChatRequest chatRequest = ChatRequest.builder().messages(buildMessages(request)).build();

        ChatResponse response = meterRegistry.timer("llm.request.duration", "model", modelName)
            .record(() -> model.chat(chatRequest));

        TokenUsage usage = response.tokenUsage();
        int in = usage != null && usage.inputTokenCount() != null ? usage.inputTokenCount() : 0;
        int out = usage != null && usage.outputTokenCount() != null ? usage.outputTokenCount() : 0;
        meterRegistry.counter("llm.tokens", "model", modelName, "type", "input").increment(in);
        meterRegistry.counter("llm.tokens", "model", modelName, "type", "output").increment(out);
        meterRegistry.counter("llm.requests", "model", modelName, "status", "success").increment();
        log.info("llm_response model={} inputTokens={} outputTokens={} finishReason={}",
            modelName, in, out, response.finishReason());

        return new LLMResponse(
            response.aiMessage().text(),
            modelName,
            in,
            out,
            response.finishReason() != null ? response.finishReason().name() : "UNKNOWN"
        );
    }

    /** Circuit open or calls failing: return a safe message rather than an exception. */
    public LLMResponse completeFallback(LLMRequest request, Throwable throwable) {
        if (throwable instanceof ModelNotConfiguredException e) {
            throw e;
        }
        meterRegistry.counter("llm.requests", "model", String.valueOf(properties.model()), "status", "fallback")
            .increment();
        log.warn("llm_fallback cause={}", throwable.getClass().getSimpleName());
        return new LLMResponse(
            "Sorry, I can't help with that right now. Please try again shortly.",
            properties.model(), 0, 0, "FALLBACK");
    }

    private List<ChatMessage> buildMessages(LLMRequest request) {
        List<ChatMessage> messages = new ArrayList<>();
        if (request.systemPrompt() != null && !request.systemPrompt().isBlank()) {
            messages.add(SystemMessage.from(request.systemPrompt()));
        }
        messages.add(UserMessage.from(request.prompt()));
        return messages;
    }

    public record LLMRequest(String prompt, String systemPrompt) {}

    public record LLMResponse(
        String content,
        String model,
        int inputTokens,
        int outputTokens,
        String finishReason
    ) {}

    public static class ModelNotConfiguredException extends RuntimeException {
        public ModelNotConfiguredException() {
            super("No LLM configured: set llm.model and llm.api-key");
        }
    }
}
