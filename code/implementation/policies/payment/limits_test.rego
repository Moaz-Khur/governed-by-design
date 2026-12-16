# Tests for payment.limits. Run with the UK example profile loaded:
#   opa test policies config/jurisdictions/uk.yaml -v

package payment.limits_test

import data.payment.limits

base := {
	"action": "payment.initiate",
	"customer_id": "C-1",
	"customer_segment": "retail",
	"authenticated": true,
	"daily_total": 0,
	"is_new_recipient": false,
}

test_small_payment_allowed if {
	limits.allow with input as object.union(base, {"amount": 50})
	limits.decision.effect == "allow" with input as object.union(base, {"amount": 50})
}

test_step_up_obligation_above_threshold if {
	d := limits.decision with input as object.union(base, {"amount": 2000})
	d.effect == "allow"
	"step_up_auth" in d.obligations
}

test_new_payee_needs_confirmation if {
	d := limits.decision with input as object.union(base, {"amount": 20, "is_new_recipient": true})
	"confirm_new_payee" in d.obligations
}

test_over_single_limit_denied if {
	d := limits.decision with input as object.union(base, {"amount": 6000})
	d.effect == "deny"
	not limits.allow with input as object.union(base, {"amount": 6000})
}

test_daily_limit_denied if {
	d := limits.decision with input as object.union(base, {"amount": 3000, "daily_total": 8000})
	d.effect == "deny"
}

test_unauthenticated_denied if {
	d := limits.decision with input as object.union(base, {"amount": 10, "authenticated": false})
	d.effect == "deny"
}

test_business_payment_above_review_threshold_escalates if {
	d := limits.decision with input as object.union(base, {"amount": 20000, "customer_segment": "business"})
	d.effect == "escalate"
}

test_unknown_segment_uses_default_limits if {
	d := limits.decision with input as object.union(base, {"amount": 1500, "customer_segment": "unknown"})
	d.effect == "deny"
}

test_threshold_is_configuration_not_code if {
	# Another jurisdiction with a lower review threshold escalates the same payment.
	d := limits.decision with input as object.union(base, {"amount": 2000})
		with data.jurisdiction.human_review.payment_amount_threshold as 1500
	d.effect == "escalate"
}

test_other_actions_not_allowed if {
	not limits.allow with input as object.union(base, {"action": "account.close", "amount": 1})
}

# The two tests shown in Implementation & Operations, IMP-15.
test_retail_at_limit_allowed if {
	limits.allow with input as {
		"action": "payment.initiate",
		"authenticated": true,
		"customer_segment": "retail",
		"amount": 5000,
	}
}

test_retail_over_limit_denied if {
	not limits.allow with input as {
		"action": "payment.initiate",
		"authenticated": true,
		"customer_segment": "retail",
		"amount": 5000.01,
	}
}
