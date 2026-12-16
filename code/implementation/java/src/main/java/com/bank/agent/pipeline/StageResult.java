package com.bank.agent.pipeline;

/**
 * Result from a pipeline stage execution.
 * Reference: Implementation & Operations, IMP-4 (Declarative Pipeline DSL)
 */
public record StageResult(
    ResultType type,
    String haltReason
) {
    public enum ResultType {
        CONTINUE,
        HALT,
        SKIP_REMAINING
    }

    public static StageResult continue_() {
        return new StageResult(ResultType.CONTINUE, null);
    }

    public static StageResult halt(String reason) {
        return new StageResult(ResultType.HALT, reason);
    }

    public static StageResult skipRemaining() {
        return new StageResult(ResultType.SKIP_REMAINING, null);
    }

    public boolean shouldHalt() {
        return type == ResultType.HALT;
    }

    public boolean shouldSkipRemaining() {
        return type == ResultType.SKIP_REMAINING;
    }
}
