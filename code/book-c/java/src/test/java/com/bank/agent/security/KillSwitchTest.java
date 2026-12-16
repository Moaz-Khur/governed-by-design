package com.bank.agent.security;

import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class KillSwitchTest {

    private final List<Object> events = new ArrayList<>();
    private final SimpleMeterRegistry registry = new SimpleMeterRegistry();
    private final KillSwitch killSwitch = new KillSwitch(registry, events::add);

    @Test
    void agentSwitchStopsOnlyThatAgent() {
        killSwitch.activateForAgent("payment", "suspicious transfers", "ops-1");
        assertThat(killSwitch.isActive("payment")).isTrue();
        assertThat(killSwitch.isActive("kyc")).isFalse();
        assertThat(events).hasSize(1);
    }

    @Test
    void globalSwitchStopsEveryAgentAndIsVisibleAsMetric() {
        killSwitch.activateGlobal("provider incident", "ops-1");
        assertThat(killSwitch.isActive("anything")).isTrue();
        assertThat(registry.get("agent.killswitch.global.active").gauge().value()).isEqualTo(1.0);

        killSwitch.deactivateGlobal("resolved", "risk-1");
        assertThat(killSwitch.isActive("anything")).isFalse();
        assertThat(registry.get("agent.killswitch.global.active").gauge().value()).isEqualTo(0.0);
    }
}
