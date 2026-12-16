# AI Agent Risk Assessment Template

**Reference**: *Governance & Risk*, Chapter 4 (Model Risk Management - SS1/23)

---

## 1. Agent Identification

| Field | Value |
|-------|-------|
| Agent Name | |
| Agent ID | |
| Version | |
| Owner (SMF) | |
| Assessment Date | |
| Next Review Date | |

---

## 2. Agent Classification

### 2.1 Tier Classification

| Tier | Description | This Agent |
|------|-------------|------------|
| **Tier 1** | Information only, no decisions | ☐ |
| **Tier 2** | Decisions within strict limits | ☐ |
| **Tier 3** | Complex decisions, human oversight | ☐ |

### 2.2 Materiality Assessment

| Factor | Low | Medium | High |
|--------|-----|--------|------|
| Financial Impact | ☐ | ☐ | ☐ |
| Customer Impact | ☐ | ☐ | ☐ |
| Regulatory Exposure | ☐ | ☐ | ☐ |
| Reputational Risk | ☐ | ☐ | ☐ |

**Overall Materiality**: ☐ Low  ☐ Medium  ☐ High

---

## 3. Risk Assessment

### 3.1 Model Risk (SS1/23)

| Risk Category | Description | Likelihood | Impact | Mitigation |
|---------------|-------------|------------|--------|------------|
| Model Accuracy | | L/M/H | L/M/H | |
| Data Quality | | L/M/H | L/M/H | |
| Concept Drift | | L/M/H | L/M/H | |
| Adversarial Attack | | L/M/H | L/M/H | |

### 3.2 Operational Risk (PRA SS1/21, FCA PS21/3)

| Risk Category | Description | Likelihood | Impact | Mitigation |
|---------------|-------------|------------|--------|------------|
| System Availability | | L/M/H | L/M/H | |
| Third-Party Dependency | | L/M/H | L/M/H | |
| Change Management | | L/M/H | L/M/H | |
| Incident Response | | L/M/H | L/M/H | |

### 3.3 Consumer Risk (Consumer Duty)

| Risk Category | Description | Likelihood | Impact | Mitigation |
|---------------|-------------|------------|--------|------------|
| Customer Harm | | L/M/H | L/M/H | |
| Unfair Outcomes | | L/M/H | L/M/H | |
| Information Quality | | L/M/H | L/M/H | |
| Vulnerable Customers | | L/M/H | L/M/H | |

### 3.4 Data Protection Risk (UK GDPR)

| Risk Category | Description | Likelihood | Impact | Mitigation |
|---------------|-------------|------------|--------|------------|
| Unlawful Processing | | L/M/H | L/M/H | |
| Data Breach | | L/M/H | L/M/H | |
| Rights Compliance | | L/M/H | L/M/H | |
| Retention | | L/M/H | L/M/H | |
| Automated Decisions (Art. 22A-22D) | | L/M/H | L/M/H | |
| International Transfers | | L/M/H | L/M/H | |

---

## 4. Controls Assessment

### 4.1 Input Controls

| Control | Implemented | Evidence | Effective |
|---------|-------------|----------|-----------|
| Input validation | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Prompt injection defence | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Rate limiting | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Authentication | ☐ Yes ☐ No | | ☐ Yes ☐ No |

### 4.2 Processing Controls

| Control | Implemented | Evidence | Effective |
|---------|-------------|----------|-----------|
| Policy enforcement | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Transaction limits | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| PII handling | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Audit logging | ☐ Yes ☐ No | | ☐ Yes ☐ No |

### 4.3 Output Controls

| Control | Implemented | Evidence | Effective |
|---------|-------------|----------|-----------|
| Output validation | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| PII redaction | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Hallucination detection | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Response limits | ☐ Yes ☐ No | | ☐ Yes ☐ No |

### 4.4 System Controls

| Control | Implemented | Evidence | Effective |
|---------|-------------|----------|-----------|
| Kill switch | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Circuit breakers | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Monitoring/alerting | ☐ Yes ☐ No | | ☐ Yes ☐ No |
| Disaster recovery | ☐ Yes ☐ No | | ☐ Yes ☐ No |

---

## 5. Third-Party Assessment (SS2/21)

### 5.1 LLM Provider

| Field | Value |
|-------|-------|
| Provider Name | |
| Service | |
| Data Location | |
| Exit Strategy | |

### 5.2 Due Diligence

| Requirement | Completed | Evidence |
|-------------|-----------|----------|
| Security assessment | ☐ Yes ☐ No | |
| Data processing agreement | ☐ Yes ☐ No | |
| Business continuity review | ☐ Yes ☐ No | |
| Performance SLAs | ☐ Yes ☐ No | |

---

## 6. Approval

### 6.1 Risk Acceptance

| Residual Risk Level | ☐ Low | ☐ Medium | ☐ High |
|---------------------|-------|----------|--------|

### 6.2 Conditions

List any conditions for approval:
1.
2.
3.

### 6.3 Sign-Off

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Risk Owner | | | |
| Model Risk (2nd Line) | | | |
| Compliance | | | |
| Technology | | | |

---

## 7. Review Schedule

| Review Type | Frequency | Next Due |
|-------------|-----------|----------|
| Ongoing monitoring | Continuous | N/A |
| Periodic review | Quarterly | |
| Full reassessment | Annual | |
| Trigger-based review | As needed | N/A |

---

*Template Version: 1.0*
*Based on: PRA SS1/23, PRA SS1/21 and FCA PS21/3, PRA SS2/21, Consumer Duty, UK GDPR as amended by the Data (Use and Access) Act 2025. Law and guidance as at December 2026; see verification/uk/A*.yml for sources.*
