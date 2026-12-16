# Volume proposal: United States

- **Volume id:** `us`
- **Working title:** Governed by Design: US Banking
- **Status:** proposed
- **Law and guidance as at:** 16 December 2026
- **Jurisdiction editor:** vacant

## 1. Scope

**Firms covered.** The volume covers insured depository institutions and their holding
companies supervised by the Federal Reserve, the OCC and the FDIC. It also covers the
consumer-protection obligations they owe under federal law (CFPB) and two state regimes
that matter for AI agents: New York (NYDFS) and Colorado. Broker-dealers, investment
advisers and insurers are out of scope for the first edition. They are candidates for
sector volumes.

**Why the US matters for AI agents in finance.**

- **The largest market, with fragmented rules.** It has the largest banking market, the
  heaviest AI investment and many supervisors.
- **Rapid change in 2025 and 2026.** The model-risk guidance that shaped model governance
  worldwide (SR 11-7 / OCC 2011-12) was rescinded in April 2026. The CFPB withdrew its
  AI adverse-action circulars in 2025. Federal policy now pushes against state AI laws.
- **Agents are on the supervisors' agenda.** The OCC has published an examiner framework
  that addresses agentic AI, and NYDFS has opened a request for information (RFI) on
  consumer-facing agentic AI.

A governance volume for the US has to explain how to govern agents when much federal
guidance is non-binding or in flux. Statute (ECOA, FCRA, UDAAP, EFTA, BSA) and state law
carry more of the weight.

## 2. Regulatory map as at December 2026

The **Verified** column records how each entry was checked:

- **opened:** the primary-source page was opened and the details confirmed.
- **seen:** the page was located on the official domain through search, and its title,
  reference and date were shown there, but it has not been opened in full.
- **unverified:** not confirmed against a primary source.

| Area | Instrument | Issuing body | Reference | Date | Primary source | Status (Dec 2026) | Verified |
|---|---|---|---|---|---|---|---|
| Model risk | Model Risk Management: Revised Guidance | FRB, OCC, FDIC | SR 26-2; OCC Bulletin 2026-13; FDIC FIL-15-2026 | 17 Apr 2026 | https://www.occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html ; https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm | In force as non-enforceable guidance. **Excludes generative and agentic AI** | opened (OCC); seen (Fed, FDIC) |
| Model risk | Supervisory Guidance on Model Risk Management | FRB / OCC | SR 11-7; OCC Bulletin 2011-12 | 4 Apr 2011 | https://www.occ.gov/news-issuances/bulletins/2011/bulletin-2011-12.html | **Rescinded 17 Apr 2026** (the rescission is confirmed in OCC 2026-13) | opened (via OCC 2026-13) |
| AI | Super Intelligence: Supervisory Framework | OCC | OCC Bulletin 2026-54; News Release 2026-97 | 4 Nov 2026 | https://www.occ.gov/news-issuances/bulletins/2026/bulletin-2026-54.html | Examiner resource. States it "does not establish supervisory expectations for banks". Covers agentic systems | opened |
| AI | Executive Order 14179, Removing Barriers to American Leadership in Artificial Intelligence | President | EO 14179, 90 FR 8741 | Signed 23 Jan 2025 | https://www.federalregister.gov/documents/2025/01/31/2025-02172/removing-barriers-to-american-leadership-in-artificial-intelligence | In force (policy) | seen |
| AI | Winning the Race: America's AI Action Plan | White House | None | Jul 2025 | https://www.whitehouse.gov/wp-content/uploads/2025/07/Americas-AI-Action-Plan.pdf | Policy | seen |
| AI | Executive Order 14365, Ensuring a National Policy Framework for Artificial Intelligence | President | EO 14365, 90 FR 58499 | Signed 11 Dec 2025 | https://www.federalregister.gov/documents/2025/12/16/2025-23092/ensuring-a-national-policy-framework-for-artificial-intelligence | In force. Directs challenges to state AI laws | seen |
| AI | Executive Order 14405, Integrating Financial Technology Innovation Into Regulatory Frameworks | President | EO 14405, 91 FR 30475 | Signed 19 May 2026 | https://www.whitehouse.gov/presidential-actions/2026/05/integrating-financial-technology-innovation-into-regulatory-frameworks/ | In force (policy) | seen |
| AI (state) | SB26-189 Automated Decision-Making Technology (repeals and re-enacts SB 24-205, the Colorado AI Act) | Colorado General Assembly | SB26-189 | Signed 14 May 2026; applies from 1 Jan 2027 | https://leg.colorado.gov/bills/sb26-189 | Final. Enforcement reported stayed pending litigation (**unverified**) | opened |
| AI (state) | Request for Information Regarding Consumer-Facing Agentic AI | NYDFS | Industry letter | 3 Dec 2026 | https://www.dfs.ny.gov/industry-guidance/industry-letters/il20261203-Request-for-Information-Regarding-Consumer-Facing-Agentic-AI | Open; closes 16 Feb 2027 | opened |
| AI (state, insurance) | Insurance Circular Letter No. 7 (2024) on AI systems and external consumer data in underwriting and pricing | NYDFS | CL 2024-07 | 11 Jul 2024 | https://www.dfs.ny.gov/industry-guidance/circular-letters/cl2024-07 | In force (guidance). Relevant to a future insurance volume | seen |
| Third parties | Interagency Guidance on Third-Party Relationships: Risk Management | FRB, FDIC, OCC | 88 FR 37920; SR 23-4; OCC Bulletin 2023-17 | Jun 2023 | https://www.federalregister.gov/documents/2023/06/09/2023-12340/interagency-guidance-on-third-party-relationships-risk-management | In force. A replacement has been proposed | **unverified** (the 2023 page was not re-opened) |
| Third parties | Proposed Third-Party Risk Management Guidance | OCC, FRB, FDIC, NCUA | FR Doc 2026-18859, 91 FR 58536 | Published 15 Sep 2026 | https://www.federalregister.gov/documents/2026/09/15/2026-18859/proposed-third-party-risk-management-guidance | Consultation closed 16 Dec 2026 | seen |
| Op. resilience | Sound Practices to Strengthen Operational Resilience | FRB, FDIC, OCC | SR 20-24; OCC Bulletin 2020-94 | 30 Oct 2020 | https://www.occ.gov/news-issuances/bulletins/2020/bulletin-2020-94.html | In force for the largest banks. Revised in 2026 only to remove references to reputation risk | seen |
| Cyber incidents | Computer-Security Incident Notification Requirements for Banking Organizations and Their Bank Service Providers | OCC, FRB, FDIC | 86 FR 66424; 12 CFR 53, 225 subpart N, 304 subpart C | Published 23 Nov 2021; compliance from 1 May 2022 | https://www.federalregister.gov/documents/2021/11/23/2021-25510/computer-security-incident-notification-requirements-for-banking-organizations-and-their-bank | In force. Notification within 36 hours | seen |
| Cyber (state) | 23 NYCRR Part 500, Cybersecurity Requirements for Financial Services Companies (Second Amendment) | NYDFS | 23 NYCRR 500 | Effective 1 Nov 2023; fully phased in 1 Nov 2025 | https://www.dfs.ny.gov/system/files/documents/2023/10/rf_fs_2amend23NYCRR500_text_20231101.pdf | In force | seen |
| Data protection | Interagency Guidelines Establishing Information Security Standards (GLBA s.501(b)) | OCC, FRB, FDIC | 12 CFR 30 App. B; 12 CFR 208 App. D-2; 12 CFR 364 App. B | 2001; Supplement A 2005 | https://www.ecfr.gov/current/title-12/chapter-I/part-30/appendix-Appendix%20B%20to%20Part%2030 | In force | seen |
| Data protection | Standards for Safeguarding Customer Information (FTC Safeguards Rule) | FTC | 16 CFR 314 | Amended 2023 | https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-314 | In force (non-bank financial institutions) | seen |
| Data access | Personal Financial Data Rights | CFPB | 12 CFR 1033 | Published 18 Nov 2024 | https://www.federalregister.gov/documents/2024/11/18/2024-25079/required-rulemaking-on-personal-financial-data-rights | Under reconsideration. Compliance dates **unverified** | seen |
| Fair lending | Equal Credit Opportunity Act (Regulation B) final rule | CFPB | 12 CFR 1002; FR Doc 2026-07804 | Published 22 Apr 2026; effective 21 Jul 2026 | https://www.federalregister.gov/documents/2026/04/22/2026-07804/equal-credit-opportunity-act-regulation-b | In force. Adverse-action reasons duty (§1002.9) unchanged | seen |
| Consumer / AI | Withdrawal of guidance documents, including Circular 2022-03 (adverse action and complex algorithms) and Circular 2023-03 | CFPB | 90 FR 20084 | 12 May 2025 | https://www.consumerfinance.gov/compliance/guidance/withdrawn-guidance/ | **Withdrawn** | opened |
| Securities | Conflicts of Interest Associated with the Use of Predictive Data Analytics (proposal) | SEC | File S7-12-23 | Proposed 2023; withdrawn 12 Jun 2025 | https://www.sec.gov/rules-regulations/2025/06/s7-12-23 | **Withdrawn** | seen |
| AML/KYC | Customer Identification Programs for banks; AML/CFT programme proposals (2026) | FinCEN | 31 CFR 1020.220; NPRMs of Apr and Nov 2026 | CIP 2003; NPRMs 2026 | https://www.federalregister.gov/documents/2026/04/10/2026-07033/anti-money-laundering-and-countering-the-financing-of-terrorism-programs | CIP in force. Reforms proposed | seen |
| Payments | Regulation E: §1005.6 liability for unauthorised transfers; §1005.11 error resolution | CFPB | 12 CFR 1005 | Long-standing | https://www.ecfr.gov/current/title-12/chapter-X/part-1005/subpart-A/section-1005.6 | In force | seen |

**Status notes to carry into the outline.**

- **The model-risk baseline has moved.**
  - SR 26-2 / OCC 2026-13 / FIL-15-2026 replaced SR 11-7 on 17 April 2026.
  - The new guidance is non-enforceable and narrows the definition of a model.
  - It **excludes generative and agentic AI** from scope, pending a further interagency
    request for information. As at December 2026 no such request had been found.
  - The US chapter on model risk therefore cannot simply say "apply SR 11-7 to the LLM".
    It has to explain what a bank does when the guidance deliberately leaves agents out.
- **Agentic AI at federal level.** The OCC's November 2026 framework is examiner-side
  only. It ties control intensity to how much agency is transferred and how much human
  oversight there is. That maps well onto the tiered governance intensity of *Governance & Risk*.
- **Adverse action and explainability.**
  - Circular 2022-03 was withdrawn on 12 May 2025. This was confirmed on the CFPB page.
  - The statutory and regulatory duty to give specific reasons for adverse action
    (ECOA / Regulation B §1002.9; FCRA) remains.
  - Explainability is still a legal requirement, but federal guidance on how to meet it
    for complex models has gone.
- **Colorado.**
  - SB 24-205 never came into force. SB26-189 repealed it and replaced it with a narrower
    automated decision-making technology (ADMT) regime from 1 January 2027. Reports say
    that regime covers lending decisions and gives rights to an explanation, to correction
    and to human review.
  - Enforcement is reported to be stayed in *xAI v. Weiser* (D. Colo.). The litigation
    status, and the Colorado AG's implementing rules, are **unverified** and come from
    secondary sources.
- **NYDFS is the most active US supervisor on AI.** Part 500 is fully in force. Its
    industry letters on AI and cyber, and its agentic-AI RFI, should feature in GOV-2 and GOV-9.

## 3. Proposed chapter outline (mirrors *Governance & Risk*)

| UK chapter | US chapter | Change |
|---|---|---|
| GOV-1 AI Agents Meet Banking Reality | GOV-1 AI Agents Meet US Banking | Light adaptation |
| GOV-2 The UK Regulatory Landscape | GOV-2 The US Regulatory Landscape: dual banking, the federal agencies, the CFPB, the states and federal preemption policy | Replace |
| GOV-3 The Governance-First Philosophy (SM&CR) | GOV-3 Governance-First without SM&CR: board oversight, 12 USC 1818 individual liability and NYDFS certifications | Replace the accountability sections |
| GOV-4 Model Risk Management (SS1/23) | GOV-4 Model Risk after SR 11-7: SR 26-2 and governing what it excludes | Replace |
| GOV-5 Operational Resilience (PS21/3) | GOV-5 Operational Resilience: the Sound Practices paper and the 36-hour notification rule | Replace |
| GOV-6 Outsourcing and Third-Party Risk (SS2/21) | GOV-6 Third-Party Risk: the 2023 guidance, the 2026 proposal and NYDFS 500.11 | Replace |
| GOV-7 Privacy and Data Protection | GOV-7 Privacy without a Federal Privacy Law: GLBA, FCRA, state privacy and ADMT laws, and Section 1033 | Replace |
| GOV-8 Consumer Duty Implementation | GOV-8 Fair Lending, UDAAP and Adverse Action for Agent Decisions | Replace |
| GOV-9 to GOV-11 Controls, Observability, Monitoring | Same, with US record-keeping and exam expectations | Light adaptation |
| GOV-12 Case Study: Payment Agent | GOV-12 Payment Agent under Regulation E and NACHA rules | Replace the regulatory sections |
| GOV-13 Case Study: KYC Agent | GOV-13 KYC Agent under the BSA, CIP and CDD rules, with the BSA officer in place of the MLRO | Replace |
| GOV-14 Lessons for Governance Teams | GOV-14 | Carry over |
| GOV-15 The Regulatory Road Ahead | GOV-15: the interagency AI RFI, the final third-party guidance, Section 1033 and preemption of state AI laws | Replace |

**Annexes needed to *Architecture & Strategy* and *Implementation & Operations*.**

- **ARC-US-1 Governance constraints.** Map SR 26-2, the third-party guidance and NYDFS
  Part 500 to ARC-3.
- **ARC-US-2 Privacy architecture.** Cover GLBA safeguards, state privacy laws and Section
  1033 data access (ARC-7).
- **IMP-US-1 Incident runbooks.** Cover the 36-hour federal clock, the NYDFS 72-hour clock
  (to be verified) and state breach-notification laws (IMP-20).
- **IMP-US-2 Adverse-action reason generation.** Explain how to produce compliant specific
  reasons from agent decisions (IMP-8 and IMP-12).
- **IMP-US-3 Payment agent build notes.** Cover Regulation E error resolution (IMP-21).
- **IMP-US-4 KYC agent build notes.** Cover CIP and CDD (IMP-22).

## 4. What carries over and what does not

**Carries over unchanged:**

- the governance-first philosophy, the three lines of defence and tiered intensity;
- the control framework, observability and monitoring chapters;
- the lessons chapter;
- *Architecture & Strategy* and *Implementation & Operations*, apart from the annexes listed above.

**Does not carry over:**

- **Individual accountability.** There is no statutory senior-manager regime like SM&CR.
- **Model risk.** There is no binding model-risk rule, and the current guidance excludes
  generative and agentic AI.
- **Consumer protection.** There is no outcomes-based Consumer Duty. Conduct expectations
  come from UDAAP and fair-lending statute.
- **Data protection.** There is no general data protection law with GDPR-style rights over
  automated decisions. Those rights come from state laws, such as Colorado from 2027.
- **Fraud reimbursement.** There is no APP-fraud reimbursement rule. Regulation E covers
  unauthorised transfers only.

## 5. Practitioners wanted

- A **model-risk lead at a US bank** (ideally above $30bn assets), on the transition from
  SR 11-7 to SR 26-2 and how GenAI is governed outside its scope.
- A **third-party risk manager** familiar with the 2023 guidance and the 2026 proposal.
- A **fair-lending or ECOA counsel**, on adverse-action reasons for AI-driven decisions.
- A **NYDFS-regulated CISO or Part 500 compliance lead**.
- A **state privacy and AI law counsel**, covering Colorado, California ADMT rules and
  others.
- A **BSA/AML officer**.
- A **payments operations lead** (Regulation E, ACH and real-time payments).

**Jurisdiction editor profile.** A US banking-regulation lawyer, or a senior risk or
compliance officer with experience across federal and state supervision. Comfortable
tracking a fast-moving federal position and explaining non-binding guidance accurately.

## 6. First good issues

1. **Open and verify the 2023 Interagency Third-Party Guidance** Federal Register page.
   Confirm 88 FR 37920, SR 23-4 and OCC 2023-17.
2. **Summarise what SR 26-2 changed from SR 11-7.** Focus on the definition of a model,
   scope and the GenAI and agentic exclusion, with paragraph citations.
3. **Track the interagency RFI on AI models** promised alongside SR 26-2, and record
   whether and when it is published.
4. **Verify the status of Colorado SB26-189.** Cover enforcement, the litigation and the
   Colorado AG's rules, using court and Colorado AG primary sources.
5. **Confirm the CFPB Section 1033 compliance dates** as at December 2026.
6. **Confirm the NYDFS Part 500 notification period and CEO/CISO certification wording**
   (500.17), with citations.
7. **Open every "seen" entry in §2** and upgrade it to "opened", or correct it.
