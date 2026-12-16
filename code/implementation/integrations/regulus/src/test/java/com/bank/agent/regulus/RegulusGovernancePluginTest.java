package com.bank.agent.regulus;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import group.esploro.regulus.observability.audit.AuditEvent.EventType;
import group.esploro.regulus.observability.audit.AuditEvent.Outcome;
import group.esploro.regulus.observability.audit.integrity.HashChainAuditChain;
import group.esploro.regulus.observability.audit.integrity.SealedAuditEvent;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

/** Runs without a model or network. Not in CI: regulus must be built from source first. */
class RegulusGovernancePluginTest {

    private final List<Map<String, Object>> emitted = new ArrayList<>();
    private final RegulusGovernancePlugin plugin = PaymentAgentApp.plugin(emitted::add);

    @Test
    void onlyInventoriedModelsAtAnApprovedTierMayBeCalled() {
        assertNull(plugin.modelRefusal("gemini-2.5-pro"));
        assertNotNull(plugin.modelRefusal("gemini-2.5-flash"));   // STANDARD: not approved for payments
        assertNotNull(plugin.modelRefusal("unknown-model"));      // falls back to EXPERIMENTAL
    }

    @Test
    void killSwitchStopsToolAndNeedsTwoOperatorsToRelease() {
        plugin.activate("tool:transferFunds", "ops:alice", "test");
        assertEquals(Optional.of("tool:transferFunds"), plugin.killSwitchScope("payment_agent", "transferFunds"));
        assertEquals(Optional.empty(), plugin.killSwitchScope("payment_agent", "getAccountBalance"));

        assertFalse(plugin.requestDeactivate("tool:transferFunds", "ops:alice", "done"));
        assertThrows(IllegalStateException.class, () -> plugin.confirmDeactivate("tool:transferFunds", "ops:alice"));
        plugin.confirmDeactivate("tool:transferFunds", "ops:bob");
        assertEquals(Optional.empty(), plugin.killSwitchScope("payment_agent", "transferFunds"));
    }

    @Test
    void globalSwitchStopsTheAgent() {
        plugin.activate(RegulusGovernancePlugin.GLOBAL, "ops:alice", "incident");
        assertEquals(Optional.of("global"), plugin.killSwitchScope("payment_agent", null));
    }

    @Test
    void auditEventsAreHashChainedAndTamperEvident() {
        plugin.record(EventType.TOOL_EXECUTION, "u1", "payment_agent", "inv-1", "transferFunds", "transferFunds",
                Outcome.SUCCESS, "ok", RegulusGovernancePlugin.redact(Map.of("from_account", "ACC-CURRENT-1")));
        plugin.record(EventType.LLM_CALL, "u1", "payment_agent", "inv-1", "model.call", "gemini-2.5-pro",
                Outcome.SUCCESS, "allowed", Map.of("model_risk_tier", "REGULATED"));
        assertTrue(plugin.verifyChain());
        assertEquals(2, emitted.size());
        assertEquals("****NT-1", ((Map<?, ?>) emitted.get(0).get("details")).get("from_account"));

        List<SealedAuditEvent> chain = new ArrayList<>(plugin.sealedEvents());
        SealedAuditEvent first = chain.get(0);
        chain.set(0, new SealedAuditEvent(first.event(), first.chainIndex(), first.previousEventHash(),
                "f".repeat(64), first.signature(), first.keyId()));
        assertFalse(new HashChainAuditChain().verify(chain));
    }
}
