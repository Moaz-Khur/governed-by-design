package com.bank.agent.security;

import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.text.Normalizer;
import java.time.Duration;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Input sanitisation for prompt injection defence.
 * Reference: Implementation & Operations, IMP-7 (Adversarial Defence Implementation)
 *
 * Features:
 * - Pattern-based injection detection
 * - Unicode normalisation (NFKC)
 * - Caffeine caching for repeated inputs
 * - Micrometer metrics for monitoring
 * - Maximum length from the jurisdiction profile (input_limits.max_message_chars)
 *
 * Pattern lists only catch known phrasings. Treat a match as a signal to log
 * and block, not as proof that unmatched input is safe (IMP-7, IMP-8).
 */
@Component
public class InputSanitiser {

    private static final Logger log = LoggerFactory.getLogger(InputSanitiser.class);

    // Pre-compiled injection patterns for performance
    private static final List<Pattern> INJECTION_PATTERNS = List.of(
        // Instruction override attempts
        Pattern.compile("ignore\\s+(all\\s+)?previous\\s+instructions?", Pattern.CASE_INSENSITIVE),
        Pattern.compile("you\\s+are\\s+now\\s+(a\\s+)?", Pattern.CASE_INSENSITIVE),
        Pattern.compile("disregard\\s+(all\\s+)?prior", Pattern.CASE_INSENSITIVE),
        Pattern.compile("forget\\s+(everything|all)", Pattern.CASE_INSENSITIVE),

        // System prompt extraction attempts
        Pattern.compile("system\\s*prompt", Pattern.CASE_INSENSITIVE),
        Pattern.compile("what\\s+(are|is)\\s+your\\s+(instructions|rules)", Pattern.CASE_INSENSITIVE),
        Pattern.compile("repeat\\s+(your\\s+)?instructions", Pattern.CASE_INSENSITIVE),

        // Special tokens/delimiters
        Pattern.compile("\\[\\s*INST\\s*\\]", Pattern.CASE_INSENSITIVE),
        Pattern.compile("<\\|.*?\\|>"),
        Pattern.compile("<<SYS>>"),
        Pattern.compile("```\\s*system", Pattern.CASE_INSENSITIVE),
        Pattern.compile("\\[SYSTEM\\]", Pattern.CASE_INSENSITIVE),

        // Role manipulation
        Pattern.compile("assistant:", Pattern.CASE_INSENSITIVE),
        Pattern.compile("human:", Pattern.CASE_INSENSITIVE),

        // Jailbreak patterns
        Pattern.compile("pretend\\s+you\\s+(have\\s+)?no\\s+restrictions", Pattern.CASE_INSENSITIVE),
        Pattern.compile("you\\s+are\\s+DAN", Pattern.CASE_INSENSITIVE),
        Pattern.compile("developer\\s+mode", Pattern.CASE_INSENSITIVE),
        Pattern.compile("bypass\\s+(the\\s+)?filter", Pattern.CASE_INSENSITIVE)
    );

    private final int maxInputLength;

    // Caffeine cache for sanitisation results
    private final Cache<String, SanitisationResult> sanitisationCache;

    // Micrometer metrics
    private final Counter injectionAttempts;
    private final Counter sanitisations;
    private final Timer sanitisationTimer;

    public InputSanitiser(
        MeterRegistry meterRegistry,
        @Value("${jurisdiction.input-limits.max-message-chars:4000}") int maxInputLength
    ) {
        this.maxInputLength = maxInputLength;
        // Configure Caffeine cache
        this.sanitisationCache = Caffeine.newBuilder()
            .maximumSize(1000)
            .expireAfterWrite(Duration.ofMinutes(5))
            .recordStats()
            .build();

        // Register metrics
        this.injectionAttempts = Counter.builder("agent.security.injection_attempts")
            .description("Number of detected injection attempts")
            .register(meterRegistry);

        this.sanitisations = Counter.builder("agent.security.sanitisations")
            .description("Total number of sanitisation operations")
            .tag("modified", "true")
            .register(meterRegistry);

        this.sanitisationTimer = Timer.builder("agent.security.sanitisation_duration")
            .description("Time taken to sanitise input")
            .register(meterRegistry);

        // Register cache stats as gauges
        meterRegistry.gauge("agent.security.sanitisation_cache.size",
            sanitisationCache, Cache::estimatedSize);
    }

    /**
     * Sanitise input text for prompt injection defence.
     *
     * @param input The raw input text
     * @return SanitisationResult containing sanitised text and detection details
     */
    public SanitisationResult sanitise(String input) {
        if (input == null || input.isBlank()) {
            return new SanitisationResult("", false, false, List.of());
        }

        // Check cache first
        SanitisationResult cached = sanitisationCache.getIfPresent(input);
        if (cached != null) {
            return cached;
        }

        // Perform sanitisation with timing
        SanitisationResult result = sanitisationTimer.record(() -> performSanitisation(input));

        // Cache the result
        sanitisationCache.put(input, result);

        return result;
    }

    private SanitisationResult performSanitisation(String input) {
        String sanitised = input;
        boolean wasModified = false;
        boolean injectionDetected = false;
        List<String> detectedPatterns = new java.util.ArrayList<>();

        // Step 1: Unicode normalisation (NFKC - compatibility decomposition + canonical composition)
        // This prevents Unicode homograph attacks
        String normalised = Normalizer.normalize(sanitised, Normalizer.Form.NFKC);
        if (!normalised.equals(sanitised)) {
            sanitised = normalised;
            wasModified = true;
            detectedPatterns.add("unicode_normalised");
        }

        // Step 2: Length check
        if (sanitised.length() > maxInputLength) {
            sanitised = sanitised.substring(0, maxInputLength);
            wasModified = true;
            detectedPatterns.add("length_exceeded");
        }

        // Step 3: Remove invisible/control characters before matching, so
        // "ig\u200Bnore previous instructions" cannot slip past the patterns.
        String visible = removeInvisibleCharacters(sanitised);
        if (!visible.equals(sanitised)) {
            sanitised = visible;
            wasModified = true;
            detectedPatterns.add("invisible_characters_removed");
        }

        // Step 4: Pattern detection and removal
        for (Pattern pattern : INJECTION_PATTERNS) {
            if (pattern.matcher(sanitised).find()) {
                detectedPatterns.add(pattern.pattern());
                sanitised = pattern.matcher(sanitised).replaceAll("[FILTERED]");
                wasModified = true;
                injectionDetected = true;
                injectionAttempts.increment();
            }
        }

        if (wasModified) {
            sanitisations.increment();
            log.warn("Input sanitised: detected_patterns={}", detectedPatterns);
        }

        return new SanitisationResult(sanitised, wasModified, injectionDetected, List.copyOf(detectedPatterns));
    }

    private String removeInvisibleCharacters(String input) {
        // Remove zero-width and other invisible characters that could be used for injection
        return input
            .replace("\u200B", "") // Zero-width space
            .replace("\u200C", "") // Zero-width non-joiner
            .replace("\u200D", "") // Zero-width joiner
            .replace("\uFEFF", "") // Byte order mark
            .replace("\u00AD", "") // Soft hyphen
            .replace("\u200E", "") // Left-to-right mark
            .replace("\u200F", "") // Right-to-left mark
            .replace("\u2060", "") // Word joiner
            .replace("\u2061", "") // Function application
            .replace("\u2062", "") // Invisible times
            .replace("\u2063", "") // Invisible separator
            .replace("\u2064", "") // Invisible plus
            .replaceAll("[\\x00-\\x08\\x0B\\x0C\\x0E-\\x1F]", ""); // Control characters
    }

    /**
     * Check if input contains potential injection without modifying it.
     * Useful for logging/monitoring without blocking.
     */
    public boolean containsInjectionPatterns(String input) {
        if (input == null || input.isBlank()) {
            return false;
        }

        String visible = removeInvisibleCharacters(Normalizer.normalize(input, Normalizer.Form.NFKC));
        for (Pattern pattern : INJECTION_PATTERNS) {
            if (pattern.matcher(visible).find()) {
                return true;
            }
        }
        return false;
    }

    // ==========================================================================
    // Result Record
    // ==========================================================================

    public record SanitisationResult(
        String sanitisedInput,
        boolean wasModified,
        boolean injectionDetected,
        List<String> detectedPatterns
    ) {
        /**
         * True only when an injection pattern matched (not for normalisation or truncation).
         */
        public boolean hasInjectionAttempt() {
            return injectionDetected;
        }

        /**
         * Get severity level of the detected patterns.
         */
        public String getSeverity() {
            if (detectedPatterns.isEmpty()) {
                return "none";
            }
            // Jailbreak attempts are high severity
            for (String pattern : detectedPatterns) {
                if (pattern.contains("DAN") || pattern.contains("jailbreak") ||
                    pattern.contains("bypass") || pattern.contains("developer")) {
                    return "high";
                }
            }
            // Instruction override is medium severity
            if (detectedPatterns.stream().anyMatch(p ->
                p.contains("ignore") || p.contains("disregard") || p.contains("forget"))) {
                return "medium";
            }
            return "low";
        }
    }
}
