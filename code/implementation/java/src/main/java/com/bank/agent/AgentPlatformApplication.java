package com.bank.agent;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;

/**
 * Entry point for the Implementation & Operations Java platform.
 * Reference: Implementation & Operations, IMP-3 (Spring Boot Platform)
 */
@SpringBootApplication
@ConfigurationPropertiesScan
public class AgentPlatformApplication {

    public static void main(String[] args) {
        SpringApplication.run(AgentPlatformApplication.class, args);
    }
}
