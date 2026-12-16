package com.bank.agent.policy;

import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.jsonPath;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.method;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withServerError;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

class PolicyEngineTest {

    private final RestClient.Builder builder = RestClient.builder();
    private final MockRestServiceServer server = MockRestServiceServer.bindTo(builder).build();
    private final PolicyEngine engine = new PolicyEngine(builder, "http://opa:8181");

    private PolicyContext payment(int amount) {
        return PolicyContext.builder()
            .action("payment.initiate")
            .subject("C-1")
            .addData("amount", amount)
            .addData("customer_segment", "business")
            .addData("authenticated", true)
            .build();
    }

    @Test
    void mapsEscalateDecisionFromOpa() {
        server.expect(requestTo("http://opa:8181/v1/data/payment/limits/decision"))
            .andExpect(method(HttpMethod.POST))
            .andExpect(jsonPath("$.input.amount").value(20000))
            .andRespond(withSuccess("""
                {"result": {"effect": "escalate", "reasons": ["above review threshold"], "obligations": ["step_up_auth"]}}
                """, MediaType.APPLICATION_JSON));

        PolicyDecision decision = engine.evaluate(payment(20000));

        assertThat(decision.effect()).isEqualTo(PolicyDecision.PolicyEffect.ESCALATE);
        assertThat(decision.obligations()).containsExactly("step_up_auth");
    }

    @Test
    void failsClosedWhenOpaErrors() {
        server.expect(requestTo("http://opa:8181/v1/data/payment/limits/decision")).andRespond(withServerError());
        assertThat(engine.evaluate(payment(10)).isDenied()).isTrue();
    }

    @Test
    void failsClosedOnEmptyResult() {
        server.expect(requestTo("http://opa:8181/v1/data/payment/limits/decision"))
            .andRespond(withSuccess("{}", MediaType.APPLICATION_JSON));
        assertThat(engine.evaluate(payment(10)).isDenied()).isTrue();
    }

    @Test
    void unknownEffectIsDenied() {
        assertThat(PolicyEngine.map(java.util.Map.of("effect", "maybe"), "p").isDenied()).isTrue();
    }
}
