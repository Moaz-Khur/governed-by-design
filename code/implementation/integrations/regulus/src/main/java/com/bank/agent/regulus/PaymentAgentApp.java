package com.bank.agent.regulus;

import com.google.adk.agents.LlmAgent;
import com.google.adk.events.Event;
import com.google.adk.runner.InMemoryRunner;
import com.google.adk.sessions.Session;
import com.google.adk.tools.FunctionTool;
import com.google.genai.types.Content;
import com.google.genai.types.Part;
import group.esploro.regulus.adk.plugins.AuditSink;
import group.esploro.regulus.adk.plugins.InMemoryKillSwitchStore;
import group.esploro.regulus.adk.plugins.ModelRegistry;
import group.esploro.regulus.adk.plugins.RegulusModelRiskPlugin.Tier;
import group.esploro.regulus.compliance.ComplianceProfile;
import group.esploro.regulus.compliance.ComplianceProfiles;
import group.esploro.regulus.compliance.ControlBinding;
import group.esploro.regulus.observability.audit.integrity.HashChainAuditChain;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * SKETCH. A Google ADK payment agent (IMP-21) with regulus controls.
 *
 * <pre>
 *   ./gradlew run                          # offline: controls and evidence, no model call
 *   GOOGLE_API_KEY=... ./gradlew run --args="Move 50 from ACC-CURRENT-1 to ACC-SAVINGS-1"
 * </pre>
 *
 * The online path has not been run end to end; see README.md.
 */
public final class PaymentAgentApp {

    static final String APP = "governed-payments";
    static final String AGENT = "payment_agent";
    // Model choice is the firm's; it must be in the inventory below with an approved tier.
    static final String MODEL = System.getenv().getOrDefault("ADK_MODEL", "gemini-2.5-pro");
    // regulus profiles relevant to a UK payment agent.
    static final List<String> PROFILES = List.of("fca-sysc", "pra-ss1-23", "uk-gdpr");

    private PaymentAgentApp() {}

    /** Model inventory (GOV-4): the firm assigns each model a tier after validation. */
    static ModelRegistry inventory() {
        return ModelRegistry.of(Map.of(
                "gemini-2.5-pro", Tier.REGULATED,
                "gemini-2.5-flash", Tier.STANDARD));
    }

    static RegulusGovernancePlugin plugin(AuditSink sink) {
        return new RegulusGovernancePlugin(
                new InMemoryKillSwitchStore(),       // IMP-10: a shared, durable store in production
                inventory(),
                Set.of(Tier.REGULATED),               // tiers validated for a money-moving agent
                new HashChainAuditChain(),
                sink,
                PROFILES);
    }

    static LlmAgent agent() {
        return LlmAgent.builder()
                .name(AGENT)
                .model(MODEL)
                .instruction("""
                        You are a banking assistant. You can check balances and start transfers.
                        Never state limits yourself: the transfer tool tells you when a payment is
                        held for approval. Never ask for or repeat full account numbers.""")
                .tools(FunctionTool.create(PaymentTools.class, "getAccountBalance"),
                        FunctionTool.create(PaymentTools.class, "transferFunds"))
                .build();
    }

    public static void main(String[] args) {
        RegulusGovernancePlugin governance = plugin(AuditSink.stdout());
        printEvidence();

        if (System.getenv("GOOGLE_API_KEY") == null) {
            offlineDemo(governance);
            return;
        }
        String prompt = args.length > 0 ? String.join(" ", args) : "What is the balance of ACC-CURRENT-1?";
        InMemoryRunner runner = new InMemoryRunner(agent(), APP, List.of(governance));
        Session session = runner.sessionService().createSession(APP, "customer-C-DEMO-1").blockingGet();
        for (Event event : runner.runAsync("customer-C-DEMO-1", session.id(),
                Content.fromParts(Part.fromText(prompt))).blockingIterable()) {
            if (event.finalResponse()) {
                System.out.println("agent: " + event.stringifyContent());
            }
        }
        System.out.println("audit chain verifies: " + governance.verifyChain());
    }

    /** Exercises the controls without a model, so the evidence can be seen with no key. */
    static void offlineDemo(RegulusGovernancePlugin governance) {
        System.out.println("model gemini-2.5-pro: " + nullToAllowed(governance.modelRefusal("gemini-2.5-pro")));
        System.out.println("model gemini-2.5-flash: " + nullToAllowed(governance.modelRefusal("gemini-2.5-flash")));
        System.out.println("model not in inventory: " + nullToAllowed(governance.modelRefusal("some-new-model")));

        governance.activate("tool:transferFunds", "ops:alice", "suspected payment fraud pattern");
        System.out.println("transferFunds stopped by: " + governance.killSwitchScope(AGENT, "transferFunds"));
        System.out.println("getAccountBalance stopped by: " + governance.killSwitchScope(AGENT, "getAccountBalance"));
        governance.requestDeactivate("tool:transferFunds", "ops:alice", "pattern explained");
        governance.confirmDeactivate("tool:transferFunds", "ops:bob");
        System.out.println("after dual-control release: " + governance.killSwitchScope(AGENT, "transferFunds"));
        System.out.println("audit chain verifies: " + governance.verifyChain());
    }

    /** The regulus control bindings this sketch relies on, as evidence for GOV-4 and GOV-5. */
    static void printEvidence() {
        Set<String> used = Set.of("kill-switch-readiness", "model-risk-tier", "model-inventory");
        for (String id : PROFILES) {
            ComplianceProfile p = ComplianceProfiles.byId(id);
            for (ControlBinding b : p.controls()) {
                if (used.contains(b.mechanism())) {
                    System.out.println(p.id() + " " + b.clause() + " " + b.mechanism() + ": " + b.rationale());
                }
            }
        }
    }

    private static String nullToAllowed(String refusal) {
        return refusal == null ? "allowed" : "refused (" + refusal + ")";
    }
}
