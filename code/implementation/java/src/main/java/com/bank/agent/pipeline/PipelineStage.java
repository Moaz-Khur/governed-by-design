package com.bank.agent.pipeline;

/**
 * Pipeline stage interface.
 * Reference: Implementation & Operations, IMP-4 (Declarative Pipeline DSL)
 */
public interface PipelineStage {

    /**
     * Process the stage context.
     *
     * @param context The current pipeline context
     * @return Result indicating whether to continue, halt, or skip
     */
    StageResult process(StageContext context);

    /**
     * Get the stage name for logging/metrics.
     */
    default String getName() {
        return this.getClass().getSimpleName();
    }
}
