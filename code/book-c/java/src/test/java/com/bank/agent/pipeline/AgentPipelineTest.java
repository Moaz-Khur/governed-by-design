package com.bank.agent.pipeline;

import com.bank.agent.core.AgentRequest;
import com.bank.agent.core.AgentResponse;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class AgentPipelineTest {

    private final AgentRequest request = AgentRequest.builder()
        .sessionId("s-1").customerId("c-1").message("hello").build();

    @Test
    void stagesRunInOrderAndLastResponseWins() {
        List<String> seen = new ArrayList<>();
        AgentPipeline pipeline = AgentPipeline.builder()
            .addStage(ctx -> { seen.add("validate"); return StageResult.continue_(); })
            .addStage(ctx -> { seen.add("respond"); ctx.setResponse(AgentResponse.success("hi")); return StageResult.continue_(); })
            .build();

        AgentResponse response = pipeline.execute(request);

        assertThat(seen).containsExactly("validate", "respond");
        assertThat(response.message()).isEqualTo("hi");
    }

    @Test
    void haltStopsPipelineAndReturnsReason() {
        List<String> seen = new ArrayList<>();
        AgentPipeline pipeline = AgentPipeline.builder()
            .addStage(ctx -> StageResult.halt("blocked by policy"))
            .addStage(ctx -> { seen.add("never"); return StageResult.continue_(); })
            .build();

        AgentResponse response = pipeline.execute(request);

        assertThat(seen).isEmpty();
        assertThat(response.status()).isEqualTo(AgentResponse.ResponseStatus.ERROR);
        assertThat(response.message()).isEqualTo("blocked by policy");
    }

    @Test
    void stageExceptionBecomesSafeError() {
        AgentPipeline pipeline = AgentPipeline.builder()
            .addStage(ctx -> { throw new IllegalStateException("boom"); })
            .build();

        assertThat(pipeline.execute(request).message()).doesNotContain("boom");
    }
}
