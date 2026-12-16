package com.bank.agent.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;

/**
 * Jurisdiction profile bound from code/implementation/config/jurisdictions/&lt;id&gt;.yaml
 * (top-level key {@code jurisdiction}). The same file feeds the Python
 * services and OPA, so a threshold is changed in one place.
 * Reference: Implementation & Operations, IMP-5, IMP-9, IMP-21
 */
@ConfigurationProperties(prefix = "jurisdiction")
public record JurisdictionProperties(
    String id,
    String name,
    String currency,
    DataResidency dataResidency,
    Map<String, Object> retention,
    HumanReview humanReview,
    PaymentLimits paymentLimits,
    InputLimits inputLimits,
    List<String> piiEntities,
    Map<String, String> contact
) {

    public record DataResidency(String basis, List<String> allowedRegions, boolean allowModelInferenceOutsideRegion) {}

    public record HumanReview(
        BigDecimal paymentAmountThreshold,
        BigDecimal stepUpAuthThreshold,
        boolean newPayeeRequiresConfirmation,
        boolean significantDecisionRequiresHuman
    ) {}

    public record PaymentLimits(String basis, Map<String, SegmentLimits> segments) {}

    public record SegmentLimits(BigDecimal single, BigDecimal daily) {}

    public record InputLimits(int maxMessageChars, int maxRequestsPerMinute) {}

    public SegmentLimits limitsFor(String segment) {
        Map<String, SegmentLimits> segments = paymentLimits.segments();
        if (segment != null && segments.containsKey(segment)) {
            return segments.get(segment);
        }
        return segments.get("default");
    }

    public boolean regionAllowed(String region) {
        return dataResidency != null && dataResidency.allowedRegions().contains(region);
    }
}
