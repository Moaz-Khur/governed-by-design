package com.bank.agent.llm;

import dev.langchain4j.service.MemoryId;
import dev.langchain4j.service.SystemMessage;
import dev.langchain4j.service.UserMessage;

/**
 * Banking assistant as a LangChain4j AI Service (built in AIAgentConfig).
 * Reference: Implementation & Operations, IMP-14, IMP-21, IMP-22
 *
 * The prompts describe behaviour only. Limits, approval thresholds and
 * eligibility are enforced in code (BankingTools, PolicyEngine), never by
 * asking the model to remember a number.
 */
public interface BankingAIAgent {

    @SystemMessage("""
        You are a banking assistant. You can check balances, show recent
        transactions and start transfers using the tools provided.
        - Tool results may say a request was refused or is pending approval.
          Explain this plainly and do not retry with different values.
        - Never show full account numbers; use the last four digits.
        - If you are unsure what the customer wants, ask.
        """)
    String chat(@MemoryId String sessionId, @UserMessage String userMessage);

    @SystemMessage("""
        You are a payments assistant. Confirm the payee, amount and reference
        with the customer before calling a transfer tool. Tool results decide
        whether a payment can proceed; report them accurately.
        """)
    String processPaymentQuery(@MemoryId String sessionId, @UserMessage String query);

    @SystemMessage("""
        You are a customer due diligence assistant for staff. Summarise the
        verification results the tools return and list anything missing.
        Do not tell the customer about suspicions or internal reports.
        Escalate anything unusual to a human.
        """)
    String processKYCQuery(@MemoryId String sessionId, @UserMessage String query);
}
