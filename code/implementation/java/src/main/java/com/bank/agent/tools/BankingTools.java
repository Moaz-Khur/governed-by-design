package com.bank.agent.tools;

import dev.langchain4j.agent.tool.Tool;
import dev.langchain4j.agent.tool.P;
import com.bank.agent.config.JurisdictionProperties;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Banking tools for AI Agent using LangChain4j @Tool annotation.
 * Reference: Implementation & Operations, IMP-14 (Agent Orchestration)
 *
 * These tools are bound to the AI Service and can be called by the model.
 * They return fixed demo data. Limits come from the jurisdiction profile
 * (JurisdictionProperties), not from constants or from the prompt.
 */
@Component
public class BankingTools {

    private static final Logger log = LoggerFactory.getLogger(BankingTools.class);

    private final Counter toolCalls;
    private final JurisdictionProperties jurisdiction;

    public BankingTools(MeterRegistry meterRegistry, JurisdictionProperties jurisdiction) {
        this.jurisdiction = jurisdiction;
        this.toolCalls = Counter.builder("agent.tool.calls")
            .description("Total tool calls by AI agents")
            .register(meterRegistry);
    }

    // ==========================================================================
    // Account Tools
    // ==========================================================================

    @Tool("Get the current balance for a bank account")
    public AccountBalance getAccountBalance(
        @P("The account identifier") String accountId
    ) {
        log.info("Tool call: getAccountBalance({})", accountId);
        toolCalls.increment();

        // In production, this would call the actual banking API
        return new AccountBalance(
            accountId,
            new BigDecimal("5432.10"),
            jurisdiction.currency(),
            new BigDecimal("5000.00"),
            LocalDateTime.now()
        );
    }

    @Tool("Get transaction history for an account")
    public List<Transaction> getTransactionHistory(
        @P("The account identifier") String accountId,
        @P("Number of days of history (default 30)") int days
    ) {
        log.info("Tool call: getTransactionHistory({}, {})", accountId, days);
        toolCalls.increment();

        // In production, this would call the actual banking API
        return List.of(
            new Transaction("TXN-001", LocalDate.now().minusDays(1), "Direct debit - streaming service",
                new BigDecimal("-15.99"), jurisdiction.currency(), "COMPLETED"),
            new Transaction("TXN-002", LocalDate.now().minusDays(2), "Salary Credit",
                new BigDecimal("3500.00"), jurisdiction.currency(), "COMPLETED"),
            new Transaction("TXN-003", LocalDate.now().minusDays(3), "Card payment - supermarket",
                new BigDecimal("-45.67"), jurisdiction.currency(), "COMPLETED")
        );
    }

    // ==========================================================================
    // Payment Tools
    // ==========================================================================

    @Tool("Transfer funds between accounts")
    public TransferResult transferFunds(
        @P("Source account ID") String fromAccount,
        @P("Destination account ID") String toAccount,
        @P("Amount to transfer") BigDecimal amount,
        @P("Payment reference (optional)") String reference
    ) {
        log.info("Tool call: transferFunds({}, {}, {}, {})", fromAccount, toAccount, amount, reference);
        toolCalls.increment();

        // Validate amount
        if (amount.compareTo(BigDecimal.ZERO) <= 0) {
            return new TransferResult(
                null, "FAILED", "Invalid amount: must be positive", null
            );
        }

        // Hold for a human above the jurisdiction's review threshold
        BigDecimal threshold = jurisdiction.humanReview().paymentAmountThreshold();
        if (amount.compareTo(threshold) > 0) {
            String confirmationId = UUID.randomUUID().toString();
            return new TransferResult(
                null, "PENDING_APPROVAL",
                "Transfers above " + threshold + " " + jurisdiction.currency() + " need human approval",
                confirmationId
            );
        }

        // In production, this would call the payment API
        String transferId = "TRF-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
        return new TransferResult(
            transferId, "PENDING",
            "Transfer initiated successfully",
            null
        );
    }

    @Tool("Get the status of a transfer")
    public TransferStatus getTransferStatus(
        @P("Transfer ID") String transferId
    ) {
        log.info("Tool call: getTransferStatus({})", transferId);
        toolCalls.increment();

        // In production, this would query the payment system
        return new TransferStatus(
            transferId,
            "COMPLETED",
            LocalDateTime.now().minusMinutes(5),
            LocalDateTime.now()
        );
    }

    // ==========================================================================
    // KYC Tools
    // ==========================================================================

    @Tool("Verify customer identity for KYC purposes")
    public IdentityVerification verifyCustomerIdentity(
        @P("Customer ID") String customerId
    ) {
        log.info("Tool call: verifyCustomerIdentity({})", customerId);
        toolCalls.increment();

        // In production, this would call the identity verification service
        return new IdentityVerification(
            customerId,
            true,
            "ENHANCED",
            LocalDate.now().minusDays(30),
            Map.of(
                "documentVerified", true,
                "addressVerified", true,
                "biometricVerified", true
            )
        );
    }

    @Tool("Check if customer is a Politically Exposed Person (PEP)")
    public PEPCheckResult checkPEPStatus(
        @P("Customer ID") String customerId
    ) {
        log.info("Tool call: checkPEPStatus({})", customerId);
        toolCalls.increment();

        // In production, this would call the PEP screening service
        return new PEPCheckResult(
            customerId,
            false,
            "NO_MATCH",
            LocalDateTime.now(),
            List.of()
        );
    }

    @Tool("Get customer risk score")
    public RiskAssessment getCustomerRiskScore(
        @P("Customer ID") String customerId
    ) {
        log.info("Tool call: getCustomerRiskScore({})", customerId);
        toolCalls.increment();

        return new RiskAssessment(
            customerId,
            "LOW",
            25,
            Map.of(
                "transactionRisk", "LOW",
                "geographicRisk", "LOW",
                "productRisk", "MEDIUM"
            ),
            LocalDateTime.now()
        );
    }

    // ==========================================================================
    // Data Records
    // ==========================================================================

    public record AccountBalance(
        String accountId,
        BigDecimal balance,
        String currency,
        BigDecimal available,
        LocalDateTime asOf
    ) {}

    public record Transaction(
        String transactionId,
        LocalDate date,
        String description,
        BigDecimal amount,
        String currency,
        String status
    ) {}

    public record TransferResult(
        String transferId,
        String status,
        String message,
        String confirmationId
    ) {}

    public record TransferStatus(
        String transferId,
        String status,
        LocalDateTime initiatedAt,
        LocalDateTime completedAt
    ) {}

    public record IdentityVerification(
        String customerId,
        boolean verified,
        String verificationLevel,
        LocalDate lastVerified,
        Map<String, Boolean> checks
    ) {}

    public record PEPCheckResult(
        String customerId,
        boolean isPEP,
        String matchStatus,
        LocalDateTime checkedAt,
        List<String> matchDetails
    ) {}

    public record RiskAssessment(
        String customerId,
        String riskLevel,
        int riskScore,
        Map<String, String> riskFactors,
        LocalDateTime assessedAt
    ) {}
}
