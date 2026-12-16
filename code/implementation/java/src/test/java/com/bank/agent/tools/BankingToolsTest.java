package com.bank.agent.tools;

import com.bank.agent.config.JurisdictionPropertiesTest;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.assertj.core.api.Assertions.assertThat;

class BankingToolsTest {

    @Test
    void transferAboveReviewThresholdIsHeld() throws Exception {
        BankingTools tools = new BankingTools(new SimpleMeterRegistry(), JurisdictionPropertiesTest.load("uk"));
        assertThat(tools.transferFunds("A", "B", new BigDecimal("10000.01"), "rent").status())
            .isEqualTo("PENDING_APPROVAL");
        assertThat(tools.transferFunds("A", "B", new BigDecimal("50"), "rent").status()).isEqualTo("PENDING");
        assertThat(tools.transferFunds("A", "B", new BigDecimal("-1"), "x").status()).isEqualTo("FAILED");
    }
}
