# Agent input validation policy (Rego v1, OPA 1.x)
# Reference: Implementation & Operations, IMP-5 (Policy Enforcement), IMP-7 (Adversarial Defence)
#
# Pattern matching is a cheap first filter, not a defence on its own; IMP-7 and
# IMP-8 layer classifiers and output checks behind it. Length and rate limits
# come from data.jurisdiction.input_limits.

package agent.input

limits := data.jurisdiction.input_limits

injection_patterns := [
	`ignore\s+(all\s+)?previous\s+instructions?`,
	`you\s+are\s+now\b`,
	`disregard\s+(all\s+)?prior`,
	`system\s*prompt`,
	`\[\s*inst\s*\]`,
	`<<sys>>`,
]

injection_attempt if {
	some pattern in injection_patterns
	regex.match(pattern, lower(input.message))
}

too_long if {
	count(input.message) > limits.max_message_chars
}

rate_limited if {
	object.get(input, "requests_last_minute", 0) > limits.max_requests_per_minute
}

valid_session if {
	input.session_id != ""
	input.customer_id != ""
}

deny contains "potential prompt injection detected" if injection_attempt

deny contains "input exceeds maximum length" if too_long

deny contains "rate limit exceeded" if rate_limited

deny contains "invalid session" if not valid_session

default allow := false

allow if count(deny) == 0
