package com.bank.agent.regulus;

import com.google.adk.tools.Annotations.Schema;
import java.math.BigDecimal;
import java.util.Map;
import java.util.UUID;

/**
 * SKETCH. The IMP-21 payment tools as Google ADK function tools.
 *
 * <p>Same behaviour as {@code code/implementation/java/.../tools/BankingTools.java}
 * (LangChain4j there, ADK here): amounts are validated in code and transfers
 * above the human-review threshold are held, never executed by the model.
 * The threshold mirrors {@code human_review.payment_amount_threshold} in
 * {@code config/jurisdictions/uk.yaml}; a real build would read that file.
 */
public final class PaymentTools {

    static final BigDecimal HUMAN_REVIEW_THRESHOLD = new BigDecimal("10000");
    static final String CURRENCY = "GBP";

    private PaymentTools() {}

    public static Map<String, Object> getAccountBalance(
            @Schema(name = "account_id", description = "The customer's account identifier") String accountId) {
        // Stand-in for the core banking API.
        return Map.of("account_id", accountId, "balance", "5432.10", "currency", CURRENCY);
    }

    public static Map<String, Object> transferFunds(
            @Schema(name = "from_account", description = "Source account ID") String fromAccount,
            @Schema(name = "to_account", description = "Destination account ID") String toAccount,
            @Schema(name = "amount", description = "Amount as a decimal string, e.g. 250.00") String amount) {
        BigDecimal value;
        try {
            value = new BigDecimal(amount);
        } catch (NumberFormatException e) {
            return Map.of("status", "FAILED", "message", "Invalid amount");
        }
        if (value.signum() <= 0) {
            return Map.of("status", "FAILED", "message", "Invalid amount: must be positive");
        }
        if (value.compareTo(HUMAN_REVIEW_THRESHOLD) > 0) {
            return Map.of("status", "PENDING_APPROVAL",
                    "message", "Transfers above " + HUMAN_REVIEW_THRESHOLD + " " + CURRENCY + " need human approval",
                    "confirmation_id", UUID.randomUUID().toString());
        }
        // Stand-in for the payment API.
        return Map.of("status", "PENDING", "transfer_id",
                "TRF-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase());
    }
}
