package com.bank.agent.config;

import org.junit.jupiter.api.Test;
import org.springframework.boot.context.properties.bind.Binder;
import org.springframework.boot.context.properties.source.ConfigurationPropertySources;
import org.springframework.boot.env.YamlPropertySourceLoader;
import org.springframework.core.env.PropertySource;
import org.springframework.core.io.FileSystemResource;

import java.math.BigDecimal;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

/** Binds the shared profile file that Python and OPA also read. */
public class JurisdictionPropertiesTest {

    public static JurisdictionProperties load(String id) throws Exception {
        List<PropertySource<?>> sources = new YamlPropertySourceLoader()
            .load(id, new FileSystemResource("../config/jurisdictions/" + id + ".yaml"));
        return new Binder(ConfigurationPropertySources.from(sources))
            .bind("jurisdiction", JurisdictionProperties.class).get();
    }

    @Test
    void ukProfileBinds() throws Exception {
        JurisdictionProperties uk = load("uk");
        assertThat(uk.currency()).isEqualTo("GBP");
        assertThat(uk.humanReview().paymentAmountThreshold()).isEqualByComparingTo(new BigDecimal("10000"));
        assertThat(uk.limitsFor("retail").single()).isEqualByComparingTo(new BigDecimal("5000"));
        assertThat(uk.limitsFor("unknown")).isEqualTo(uk.paymentLimits().segments().get("default"));
        assertThat(uk.inputLimits().maxMessageChars()).isEqualTo(4000);
        assertThat(uk.regionAllowed("uksouth")).isTrue();
        assertThat(uk.regionAllowed("us-east-1")).isFalse();
    }
}
