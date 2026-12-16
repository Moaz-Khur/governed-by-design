package com.bank.agent.config;

import com.bank.agent.llm.BankingAIAgent;
import com.bank.agent.tools.BankingTools;
import dev.langchain4j.memory.chat.MessageWindowChatMemory;
import dev.langchain4j.model.anthropic.AnthropicChatModel;
import dev.langchain4j.model.chat.ChatModel;
import dev.langchain4j.model.openai.OpenAiChatModel;
import dev.langchain4j.service.AiServices;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnExpression;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * LangChain4j 1.x wiring: a ChatModel and an AI Service with tools.
 * Only active when llm.api-key and llm.model are set, so the rest of the
 * platform (policy, kill switch, sanitiser) runs without an API key.
 * Reference: Implementation & Operations, IMP-3, IMP-6, IMP-14
 */
@Configuration
@ConditionalOnExpression("'${llm.api-key:}' != '' and '${llm.model:}' != ''")
public class AIAgentConfig {

    private static final Logger log = LoggerFactory.getLogger(AIAgentConfig.class);

    @Bean
    public ChatModel chatModel(LlmProperties llm) {
        log.info("Configuring {} chat model {}", llm.provider(), llm.model());
        return switch (llm.provider()) {
            case "anthropic" -> AnthropicChatModel.builder()
                .apiKey(llm.apiKey())
                .modelName(llm.model())
                .timeout(llm.timeout())
                .temperature(llm.temperature())
                .maxTokens(llm.maxTokens())
                .build();
            case "openai" -> OpenAiChatModel.builder()
                .apiKey(llm.apiKey())
                .modelName(llm.model())
                .timeout(llm.timeout())
                .temperature(llm.temperature())
                .maxTokens(llm.maxTokens())
                // Request/response logging is off: prompts contain personal data.
                .logRequests(false)
                .logResponses(false)
                .build();
            default -> throw new IllegalStateException("Unsupported llm.provider: " + llm.provider());
        };
    }

    @Bean
    public BankingAIAgent bankingAIAgent(
        ChatModel chatModel,
        BankingTools bankingTools,
        @Value("${agent.memory.max-messages:20}") int maxMessages
    ) {
        return AiServices.builder(BankingAIAgent.class)
            .chatModel(chatModel)
            .tools(bankingTools)
            .chatMemoryProvider(memoryId -> MessageWindowChatMemory.withMaxMessages(maxMessages))
            .build();
    }
}
