package com.bank.agent.pipeline;

import com.bank.agent.core.AgentRequest;
import com.bank.agent.core.AgentResponse;
import io.github.resilience4j.circuitbreaker.CircuitBreaker;
import io.github.resilience4j.circuitbreaker.CircuitBreakerConfig;
import io.github.resilience4j.circuitbreaker.CircuitBreakerRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.ArrayList;
import java.util.List;

/**
 * Declarative agent pipeline with stage-based processing.
 * Reference: Implementation & Operations, IMP-4 (Declarative Pipeline DSL)
 */
public class AgentPipeline {

    private static final Logger log = LoggerFactory.getLogger(AgentPipeline.class);

    private final List<PipelineStage> stages;
    private final CircuitBreaker circuitBreaker;
    private final String name;

    private AgentPipeline(Builder builder) {
        this.stages = List.copyOf(builder.stages);
        this.name = builder.name;
        this.circuitBreaker = builder.circuitBreakerRegistry != null
            ? builder.circuitBreakerRegistry.circuitBreaker(builder.name, builder.circuitBreakerConfig)
            : null;
    }

    public AgentResponse execute(AgentRequest request) {
        if (circuitBreaker != null) {
            return circuitBreaker.executeSupplier(() -> executeInternal(request));
        }
        return executeInternal(request);
    }

    private AgentResponse executeInternal(AgentRequest request) {
        StageContext context = new StageContext(request);

        for (PipelineStage stage : stages) {
            log.debug("Executing stage: {} for session: {}", stage.getName(), request.sessionId());

            try {
                StageResult result = stage.process(context);

                if (result.shouldHalt()) {
                    log.info("Pipeline halted at stage: {} reason: {}", stage.getName(), result.haltReason());
                    return AgentResponse.error(result.haltReason());
                }

                if (result.shouldSkipRemaining()) {
                    log.info("Skipping remaining stages after: {}", stage.getName());
                    break;
                }

            } catch (Exception e) {
                log.error("Stage {} failed", stage.getName(), e);
                return AgentResponse.error("An error occurred processing your request");
            }
        }

        return context.getResponse();
    }

    public static Builder builder() {
        return new Builder();
    }

    public static class Builder {
        private final List<PipelineStage> stages = new ArrayList<>();
        private String name = "default";
        private CircuitBreakerRegistry circuitBreakerRegistry;
        private CircuitBreakerConfig circuitBreakerConfig;

        public Builder name(String name) {
            this.name = name;
            return this;
        }

        public Builder addStage(PipelineStage stage) {
            this.stages.add(stage);
            return this;
        }

        public Builder withCircuitBreaker(String name, CircuitBreakerConfig config) {
            this.name = name;
            this.circuitBreakerRegistry = CircuitBreakerRegistry.ofDefaults();
            this.circuitBreakerConfig = config;
            return this;
        }

        public AgentPipeline build() {
            return new AgentPipeline(this);
        }
    }
}
