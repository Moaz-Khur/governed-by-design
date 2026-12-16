# AI Agent Governance Checklist

**Reference**: *Governance & Risk*, Chapter 9 (Control Framework for AI Agents)

Use this checklist before deploying any AI agent to production.

---

## Pre-Deployment Checklist

### 1. Accountability & Ownership

- [ ] Senior Manager Function (SMF) owner identified
- [ ] Clear accountability documented in SM&CR statement
- [ ] Escalation paths defined
- [ ] Incident response owner assigned

### 2. Regulatory Compliance

#### SS1/23 (Model Risk)
- [ ] Models in the agent classified by materiality and complexity tier (tier scheme is the firm's own; SS1/23 does not prescribe it)
- [ ] Independent validation completed, with scope proportionate to tier
- [ ] Ongoing monitoring plan approved
- [ ] Model inventory updated

#### Operational Resilience (PRA SS1/21, FCA PS21/3; in steady state since 31 March 2025)
- [ ] Important Business Service impact assessed
- [ ] Impact tolerance defined
- [ ] Recovery procedures documented and tested
- [ ] Scenario testing completed
- [ ] Incident classification mapped to the operational incident reporting thresholds (apply from 18 March 2027)

#### SS2/21 (Outsourcing)
- [ ] Third-party due diligence completed
- [ ] Data processing agreements in place
- [ ] Exit strategy documented
- [ ] Concentration risk assessed
- [ ] Materiality assessed; if material, arrangement captured for notification and the material third-party register (from 18 March 2027)
- [ ] Whether the provider or its cloud platform is a designated critical third party noted (designation does not reduce the firm's own responsibility)

#### Consumer Duty
- [ ] Customer outcome assessment completed
- [ ] Vulnerable customer considerations documented
- [ ] Fair value assessment (if applicable)
- [ ] Customer communication reviewed

#### UK GDPR (as amended by the Data (Use and Access) Act 2025)
- [ ] Lawful basis identified
- [ ] DPIA completed
- [ ] Solely automated significant decisions identified; Article 22C safeguards in place (information, representations, human intervention, contest)
- [ ] International transfer mechanism recorded (adequacy regulations incl. UK-US data bridge, IDTA or UK Addendum)
- [ ] Data minimisation verified
- [ ] Retention policy defined

### 3. Technical Controls

#### Input Controls
- [ ] Input validation implemented
- [ ] Prompt injection defences active
- [ ] Rate limiting configured
- [ ] Authentication required

#### Processing Controls
- [ ] Policy engine integrated
- [ ] Transaction limits enforced
- [ ] PII detection enabled
- [ ] Audit logging active

#### Output Controls
- [ ] Output validation implemented
- [ ] PII redaction verified
- [ ] Response length limits set
- [ ] Prohibited content filtering active

#### System Controls
- [ ] Kill switch tested
- [ ] Circuit breakers configured
- [ ] Monitoring dashboards created
- [ ] Alerts configured

### 4. Testing

- [ ] Unit tests passing
- [ ] Integration tests passing
- [ ] Adversarial testing completed
- [ ] Load testing completed
- [ ] User acceptance testing signed off
- [ ] Regulatory scenario testing completed

### 5. Documentation

- [ ] System design document approved
- [ ] Runbook created
- [ ] User documentation available
- [ ] Training materials prepared

### 6. Monitoring & Reporting

- [ ] KPIs defined
- [ ] Dashboards configured
- [ ] Alert thresholds set
- [ ] Reporting schedule agreed

---

## Approval Sign-Off

| Checkpoint | Approver | Date | Signature |
|------------|----------|------|-----------|
| Risk Assessment | | | |
| Technical Review | | | |
| Compliance Review | | | |
| Business Sign-Off | | | |
| Go-Live Approval | | | |

---

## Post-Deployment

### First 24 Hours
- [ ] Enhanced monitoring active
- [ ] On-call support available
- [ ] Rollback procedure ready
- [ ] Stakeholders notified

### First Week
- [ ] Daily metrics review
- [ ] Customer feedback monitored
- [ ] No critical issues
- [ ] Performance baseline established

### First Month
- [ ] Weekly review completed
- [ ] Metrics within tolerance
- [ ] No regulatory concerns raised
- [ ] Lessons learned documented

---

*Checklist Version: 1.0*
