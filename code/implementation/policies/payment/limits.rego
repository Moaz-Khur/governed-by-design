# Payment limits policy (Rego v1, OPA 1.x)
# Reference: Implementation & Operations, IMP-5 (Policy Enforcement), IMP-21 (Payment Agent)
#
# Thresholds come from the jurisdiction profile loaded as data.jurisdiction
# (code/implementation/config/jurisdictions/<id>.yaml). Nothing jurisdiction-specific
# is hard-coded here.
#
#   opa eval -d policies -d config/jurisdictions/uk.yaml \
#     -i input.json 'data.payment.limits.decision'

package payment.limits

j := data.jurisdiction

# Limits for the caller's segment, falling back to "default".
limits := j.payment_limits.segments[input.customer_segment] if {
	j.payment_limits.segments[input.customer_segment]
} else := j.payment_limits.segments["default"]

# Reasons to deny. Each is a human-readable string.
deny contains "customer not authenticated" if {
	not input.authenticated
}

deny contains "amount must be positive" if {
	input.amount <= 0
}

deny contains msg if {
	input.amount > limits.single
	msg := sprintf("amount %v exceeds single-payment limit of %v %v", [input.amount, limits.single, j.currency])
}

deny contains msg if {
	object.get(input, "daily_total", 0) + input.amount > limits.daily
	msg := sprintf("amount would exceed daily limit of %v %v", [limits.daily, j.currency])
}

# Hold for a human when above the jurisdiction's review threshold.
escalate contains msg if {
	input.amount > j.human_review.payment_amount_threshold
	msg := sprintf("amount above human-review threshold of %v %v", [j.human_review.payment_amount_threshold, j.currency])
}

obligations contains "step_up_auth" if {
	input.amount > j.human_review.step_up_auth_threshold
}

obligations contains "confirm_new_payee" if {
	j.human_review.new_payee_requires_confirmation
	input.is_new_recipient == true
}

# Default deny: an action that is not a payment initiation never matches allow.
default allow := false

allow if {
	input.action == "payment.initiate"
	count(deny) == 0
	count(escalate) == 0
}

# Single structured decision for callers (Java PolicyEngine, Python OpaToolPolicy).
default decision := {"effect": "deny", "reasons": ["no matching rule"], "obligations": []}

decision := {"effect": "deny", "reasons": sort(deny), "obligations": []} if {
	count(deny) > 0
}

decision := {"effect": "escalate", "reasons": sort(escalate), "obligations": sort(obligations)} if {
	input.action == "payment.initiate"
	count(deny) == 0
	count(escalate) > 0
}

decision := {"effect": "allow", "reasons": [], "obligations": sort(obligations)} if {
	allow
}
