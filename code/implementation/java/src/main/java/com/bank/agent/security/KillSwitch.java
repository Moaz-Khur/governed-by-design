package com.bank.agent.security;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.Gauge;
import io.micrometer.core.instrument.MeterRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Kill switch implementation for emergency agent shutdown.
 * Reference: Implementation & Operations, IMP-10 (Kill Switches & Circuit Breakers)
 *
 * Features:
 * - Global and per-agent kill switches
 * - Micrometer metrics for monitoring
 * - Event publishing for integration
 * - Audit logging for compliance
 *
 * State is held in memory, so this is correct for a single instance only.
 * With several replicas, keep the switch state in a shared store (for
 * example Redis or a feature-flag service) and have every instance read it.
 */
@Component
public class KillSwitch {

    private static final Logger log = LoggerFactory.getLogger(KillSwitch.class);

    private final AtomicBoolean globalKillSwitch = new AtomicBoolean(false);
    private final Map<String, AgentKillState> agentKillStates = new ConcurrentHashMap<>();

    private final Counter killSwitchActivations;
    private final Counter killSwitchDeactivations;
    private final ApplicationEventPublisher eventPublisher;

    public KillSwitch(MeterRegistry meterRegistry, ApplicationEventPublisher eventPublisher) {
        this.eventPublisher = eventPublisher;

        // Register metrics
        this.killSwitchActivations = Counter.builder("agent.killswitch.activations")
            .description("Number of kill switch activations")
            .tag("type", "counter")
            .register(meterRegistry);

        this.killSwitchDeactivations = Counter.builder("agent.killswitch.deactivations")
            .description("Number of kill switch deactivations")
            .tag("type", "counter")
            .register(meterRegistry);

        // Gauge for current state
        Gauge.builder("agent.killswitch.global.active", globalKillSwitch, b -> b.get() ? 1.0 : 0.0)
            .description("Whether global kill switch is active (1=active, 0=inactive)")
            .register(meterRegistry);

        Gauge.builder("agent.killswitch.agents.count", agentKillStates, Map::size)
            .description("Number of agents with active kill switches")
            .register(meterRegistry);
    }

    /**
     * True if the kill switch is engaged for this agent (globally or individually),
     * i.e. the agent must NOT process requests.
     */
    public boolean isActive(String agentId) {
        if (globalKillSwitch.get()) {
            return true;
        }
        AgentKillState state = agentKillStates.get(agentId);
        return state != null && state.active;
    }

    /**
     * Activate the global kill switch - stops ALL agents.
     * This is a critical safety control for regulatory compliance.
     */
    public void activateGlobal(String reason, String activatedBy) {
        globalKillSwitch.set(true);
        killSwitchActivations.increment();

        log.error("GLOBAL KILL SWITCH ACTIVATED: reason={}, by={}", reason, activatedBy);

        // Publish event for other components
        eventPublisher.publishEvent(new KillSwitchEvent(
            "GLOBAL", true, reason, activatedBy, Instant.now()
        ));

        notifyKillSwitchActivation("GLOBAL", reason, activatedBy);
    }

    /**
     * Deactivate the global kill switch.
     */
    public void deactivateGlobal(String reason, String deactivatedBy) {
        globalKillSwitch.set(false);
        killSwitchDeactivations.increment();

        log.info("Global kill switch deactivated: reason={}, by={}", reason, deactivatedBy);

        eventPublisher.publishEvent(new KillSwitchEvent(
            "GLOBAL", false, reason, deactivatedBy, Instant.now()
        ));
    }

    /**
     * Activate kill switch for a specific agent.
     */
    public void activateForAgent(String agentId, String reason, String activatedBy) {
        agentKillStates.put(agentId, new AgentKillState(true, reason, activatedBy, Instant.now()));
        killSwitchActivations.increment();

        log.error("KILL SWITCH ACTIVATED for agent {}: reason={}, by={}", agentId, reason, activatedBy);

        eventPublisher.publishEvent(new KillSwitchEvent(
            agentId, true, reason, activatedBy, Instant.now()
        ));

        notifyKillSwitchActivation(agentId, reason, activatedBy);
    }

    /**
     * Deactivate kill switch for a specific agent.
     */
    public void deactivateForAgent(String agentId, String reason, String deactivatedBy) {
        agentKillStates.remove(agentId);
        killSwitchDeactivations.increment();

        log.info("Kill switch deactivated for agent {}: reason={}, by={}", agentId, reason, deactivatedBy);

        eventPublisher.publishEvent(new KillSwitchEvent(
            agentId, false, reason, deactivatedBy, Instant.now()
        ));
    }

    /**
     * Get current kill switch status.
     */
    public KillSwitchStatus getStatus() {
        return new KillSwitchStatus(
            globalKillSwitch.get(),
            Map.copyOf(agentKillStates)
        );
    }

    private void notifyKillSwitchActivation(String target, String reason, String activatedBy) {
        // In production, this would:
        // 1. Send PagerDuty/OpsGenie alert
        // 2. Post to Slack/Teams
        // 3. Create incident ticket
        // 4. Notify risk officer
        // 5. Update status page
    }

    // ==========================================================================
    // Records and Events
    // ==========================================================================

    public record AgentKillState(
        boolean active,
        String reason,
        String activatedBy,
        Instant activatedAt
    ) {}

    public record KillSwitchStatus(
        boolean globalActive,
        Map<String, AgentKillState> agentStates
    ) {}

    /**
     * Event published when kill switch state changes.
     * Can be consumed by other components for audit, notification, etc.
     */
    public record KillSwitchEvent(
        String target,
        boolean activated,
        String reason,
        String actor,
        Instant timestamp
    ) {}
}
