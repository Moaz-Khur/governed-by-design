package com.bank.agent.controller;

import com.bank.agent.llm.BankingAIAgent;
import com.bank.agent.llm.LLMGateway;
import com.bank.agent.llm.LLMGateway.LLMRequest;
import com.bank.agent.llm.LLMGateway.LLMResponse;
import com.bank.agent.rag.RAGService;
import com.bank.agent.rag.RAGService.QueryResult;
import com.bank.agent.security.InputSanitiser;
import com.bank.agent.security.KillSwitch;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Customer-facing agent API.
 * Reference: Implementation & Operations, IMP-6, IMP-7, IMP-10, IMP-13, IMP-14
 *
 * Order of checks on every chat request: kill switch, input sanitiser,
 * then the agent. Tool calls inside the agent go through BankingTools,
 * which applies the jurisdiction's limits in code.
 */
@RestController
@RequestMapping("/api/v1")
public class AgentController {

    private static final Logger log = LoggerFactory.getLogger(AgentController.class);

    private final ObjectProvider<BankingAIAgent> bankingAgent;
    private final LLMGateway llmGateway;
    private final ObjectProvider<RAGService> ragService;
    private final KillSwitch killSwitch;
    private final InputSanitiser sanitiser;

    public AgentController(
        ObjectProvider<BankingAIAgent> bankingAgent,
        LLMGateway llmGateway,
        ObjectProvider<RAGService> ragService,
        KillSwitch killSwitch,
        InputSanitiser sanitiser
    ) {
        this.bankingAgent = bankingAgent;
        this.llmGateway = llmGateway;
        this.ragService = ragService;
        this.killSwitch = killSwitch;
        this.sanitiser = sanitiser;
    }

    @PostMapping("/agent/chat")
    public ResponseEntity<AgentChatResponse> chat(@Valid @RequestBody AgentChatRequest request) {
        if (killSwitch.isActive(request.agentType())) {
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                .body(new AgentChatResponse("unavailable", "This service is temporarily unavailable.",
                    request.sessionId()));
        }
        InputSanitiser.SanitisationResult clean = sanitiser.sanitise(request.message());
        if (clean.hasInjectionAttempt()) {
            log.warn("input_blocked session={} severity={}", request.sessionId(), clean.getSeverity());
            return ResponseEntity.unprocessableEntity()
                .body(new AgentChatResponse("blocked", "Sorry, I can't process that request.", request.sessionId()));
        }
        BankingAIAgent agent = bankingAgent.getIfAvailable();
        if (agent == null) {
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                .body(new AgentChatResponse("unavailable", "No model configured.", request.sessionId()));
        }
        String reply = switch (request.agentType()) {
            case "payment" -> agent.processPaymentQuery(request.sessionId(), clean.sanitisedInput());
            case "kyc" -> agent.processKYCQuery(request.sessionId(), clean.sanitisedInput());
            default -> agent.chat(request.sessionId(), clean.sanitisedInput());
        };
        return ResponseEntity.ok(new AgentChatResponse("success", reply, request.sessionId()));
    }

    @PostMapping("/llm/complete")
    public ResponseEntity<LLMResponse> complete(@Valid @RequestBody CompletionRequest request) {
        if (!llmGateway.available()) {
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).build();
        }
        return ResponseEntity.ok(llmGateway.complete(new LLMRequest(request.prompt(), request.systemPrompt())));
    }

    @PostMapping("/rag/query")
    public ResponseEntity<QueryResult> ragQuery(@Valid @RequestBody RAGQueryRequest request) {
        RAGService rag = ragService.getIfAvailable();
        if (rag == null) {
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).build();
        }
        return ResponseEntity.ok(rag.query(request.query(), request.topK()));
    }

    public record AgentChatRequest(
        @NotBlank @Size(max = 8000) String message,
        @NotBlank @Size(max = 100) String sessionId,
        @Pattern(regexp = "general|payment|kyc") String agentType
    ) {
        public AgentChatRequest {
            if (agentType == null) {
                agentType = "general";
            }
        }
    }

    public record AgentChatResponse(String status, String content, String sessionId) {}

    public record CompletionRequest(@NotBlank @Size(max = 32000) String prompt, String systemPrompt) {}

    public record RAGQueryRequest(@NotBlank String query, Integer topK) {
        public RAGQueryRequest {
            if (topK == null) {
                topK = 5;
            }
        }
    }
}
