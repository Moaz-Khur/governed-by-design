# Volume proposal: EU Financial Services

- **Volume id:** `eu`
- **Working title:** Governed by Design: EU Financial Services
- **Status:** proposed
- **Law and guidance as at:** 16 December 2026
- **Jurisdiction editor:** vacant

## 1. Scope

**Firms covered.** The volume covers credit institutions and investment firms under
EU-level law: CRD/CRR, MiFID II, DORA, the AI Act, GDPR and the consumer credit
directives. It is about EU-level instruments. National transposition and national
supervisory practice (for example BaFin, ACPR, Banca d'Italia, the Central Bank of
Ireland and De Nederlandsche Bank) are flagged where they matter. Each member state could
later have a short national annex. Insurers are out of scope apart from analogies; they
belong in an insurance sector volume.

**Why the EU matters for AI agents in finance.**

- **AI-specific law.** The AI Act is the first horizontal AI statute to apply directly to
  banks. Creditworthiness assessment of natural persons is a listed high-risk use. After
  the 2026 Digital Omnibus on AI, its high-risk obligations apply from 2 December 2027.
- **Third-party oversight.** DORA has applied since 17 January 2025. It creates direct
  oversight of critical ICT third-party providers, a group that now includes major cloud
  providers.
- **Automated decisions.** GDPR article 22, as interpreted in *SCHUFA* (C-634/21) and
  *Dun & Bradstreet Austria* (C-203/22), governs automated credit decisions and the
  explanations firms must give.

An AI agent in an EU bank sits where all these regimes meet.

## 2. Regulatory map as at December 2026

EUR-Lex pages returned empty content to automated fetching during research. Where an
EUR-Lex entry is marked "seen", its title, reference and date were shown on the EUR-Lex
page in search results.

The **Verified** column records how each entry was checked:

- **opened:** the primary-source page or PDF was opened and the details confirmed.
- **seen:** the page was located on the official domain through search, and its title,
  reference and date were shown there, but it has not been opened in full.
- **unverified:** not confirmed against a primary source.

| Area | Instrument | Issuing body | Reference | Date | Primary source | Status (Dec 2026) | Verified |
|---|---|---|---|---|---|---|---|
| AI | Regulation laying down harmonised rules on artificial intelligence (AI Act) | European Parliament and Council | Regulation (EU) 2024/1689 | 13 Jun 2024; in force 1 Aug 2024 | https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng | In force, phased. Prohibitions and AI literacy from 2 Feb 2025; general-purpose AI (GPAI) from 2 Aug 2025; art. 50 transparency from 2 Aug 2026; Annex III high-risk from **2 Dec 2027** (as amended) | seen. Original phase dates not re-opened (**unverified**) |
| AI | Digital Omnibus on AI: Regulation amending Regulations (EU) 2024/1689, 2018/1139 and 2023/1230 as regards the simplification of the implementation of harmonised rules on AI | European Parliament and Council | Regulation (EU) 2026/1744 | Adopted 8 Jul 2026; in force 27 Jul 2026 | https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng ; https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force | In force. Annex III high-risk (including point 5(b), creditworthiness) from 2 Dec 2027; Annex I from 2 Aug 2028 | opened (Commission page) |
| AI | ESAs' statement on a consistent, risk-based approach to ICT risks from frontier AI models | Joint Committee of EBA, EIOPA and ESMA | JC 2026 25 | 31 Jul 2026 | https://www.esma.europa.eu/sites/default/files/2026-07/JC_2026_25_ESA_statement_on_frontier_AI_models.pdf | Supervisory statement (no new requirements) | opened |
| AI | Public Statement on AI and investment services | ESMA | ESMA35-335435667-5924 | 30 May 2024 | https://www.esma.europa.eu/sites/default/files/2024-05/ESMA35-335435667-5924__Public_Statement_on_AI_and_investment_services.pdf | Current. Applies existing MiFID II rules | opened |
| AI | Opinion on Artificial Intelligence governance and risk management | EIOPA | Final reference number **unverified** | 6 Aug 2025 | https://www.eiopa.europa.eu/publications/opinion-artificial-intelligence-governance-and-risk-management_en | Final (insurance; useful by analogy) | opened |
| Model risk (credit) | Guidelines on loan origination and monitoring (s.4.3.4, automated models in creditworthiness assessment) | EBA | EBA/GL/2020/06 | 29 May 2020; application date **unverified** (believed 30 Jun 2021) | https://www.eba.europa.eu/sites/default/files/document_library/Publications/Guidelines/2020/Guidelines%20on%20loan%20origination%20and%20monitoring/884283/EBA%20GL%202020%2006%20Final%20Report%20on%20GL%20on%20loan%20origination%20and%20monitoring.pdf | In force | opened |
| Model risk (internal models) | ECB guide to internal models | ECB Banking Supervision | None | Current version and date **unverified** | https://www.bankingsupervision.europa.eu/activities/internal_models/html/index.en.html | Supervisory guide (internal models only) | **unverified** |
| Outsourcing | Guidelines on outsourcing arrangements | EBA | EBA/GL/2019/02 | 25 Feb 2019; applied 30 Sep 2019 | https://www.eba.europa.eu/sites/default/files/documents/10180/2551996/38c80601-f5d7-4855-8ba3-702423665479/EBA%20revised%20Guidelines%20on%20outsourcing%20arrangements.pdf | In force for non-ICT outsourcing. To be repealed | opened |
| Third parties | Guidelines on the sound management of third-party risk related to non-ICT services | EBA | GL number not seen | Final report 18 Sep 2026 | https://www.eba.europa.eu/activities/single-rulebook/regulatory-activities/internal-governance/guidelines-third-party-risk-management | Final. Application date not yet set | opened |
| Op. resilience / ICT | Regulation on digital operational resilience for the financial sector (DORA) | European Parliament and Council | Regulation (EU) 2022/2554 | 14 Dec 2022; applies 17 Jan 2025 | https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng | In force | seen |
| ICT third parties | ITS on the register of information | Commission | Implementing Regulation (EU) 2024/2956 | 2024 | https://www.eba.europa.eu/sites/default/files/2025-03/31bb6e60-7d10-4405-a8c5-9f04934630ac/20250328%20-%20DORA%20RoI%20reporting%20FAQ%20(updated).pdf | In force | seen (via EBA FAQ) |
| ICT third parties | RTS on the harmonisation of conditions for oversight activities | Commission | Delegated Regulation (EU) 2025/295 | 2025 | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32025R0295 | In force | seen |
| ICT third parties | Designation of critical ICT third-party service providers (second list) | ESAs | DORA art. 31 | 16 Dec 2026 (first list 18 Nov 2025) | https://www.esma.europa.eu/press-news/esma-news/eba-eiopa-and-esma-designate-19-ict-third-party-providers-critical-based-their | 19 providers designated | opened |
| Incident reporting | RTS on content and time limits for major ICT incident reports; ITS on templates | Commission | Delegated Regulation (EU) 2025/301; Implementing Regulation (EU) 2025/302 | OJ 20 Feb 2025 | https://eur-lex.europa.eu/eli/reg_impl/2025/302/oj/eng | In force. Intermediate report within 72 hours, final report within one month. Initial-notification deadline **unverified** | seen |
| ICT risk | Guidelines amending EBA/GL/2019/04 on ICT and security risk management | EBA | EBA/GL/2025/02 | 11 Feb 2025; applies 20 May 2025 | https://www.eba.europa.eu/publications-and-media/press-releases/eba-amends-its-guidelines-ict-and-security-risk-management-measures-context-dora-application | In force. Reduced to PSD2 payment-service-user scope | opened |
| Data protection | General Data Protection Regulation (arts 15(1)(h) and 22) | European Parliament and Council | Regulation (EU) 2016/679 | Applies 25 May 2018 | https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng | In force. Digital Omnibus amendments (COM(2025) 837) still a proposal | **unverified** (text not opened in this research) |
| Data protection | Judgment in Case C-634/21 *SCHUFA Holding (Scoring)* | CJEU | ECLI:EU:C:2023:957 | 7 Dec 2023 | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62021CJ0634 | Binding interpretation | seen |
| Data protection | Judgment in Case C-203/22 *Dun & Bradstreet Austria* | CJEU | ECLI:EU:C:2025:117 | 27 Feb 2025 | https://curia.europa.eu/site/upload/docs/application/pdf/2025-02/cp250022en.pdf | Binding interpretation | opened (press release) |
| Consumer credit | Directive on credit agreements for consumers (CCD2), including art. 18 creditworthiness assessment | European Parliament and Council | Directive (EU) 2023/2225 | 18 Oct 2023; transposition due 20 Nov 2025; applies 20 Nov 2026 | https://eur-lex.europa.eu/eli/dir/2023/2225/oj/eng | Applies through national law. Several member states late. Art. 18 wording on human intervention **unverified** | seen |
| Suitability | Delegated Regulation (EU) 2017/565 art. 54; ESMA Guidelines on certain aspects of the MiFID II suitability requirements | Commission; ESMA | 2017/565; ESMA35-43-3172 | Guidelines apply 3 Oct 2023 | https://www.esma.europa.eu/sites/default/files/2023-04/ESMA35-43-3172_Guidelines_on_certain_aspects_of_the_MiFID_II_suitability_requirements.pdf | In force | opened (guidelines) |
| Accountability | Joint ESMA and EBA Guidelines on the assessment of the suitability of members of the management body and key function holders | EBA and ESMA | EBA/GL/2021/06; ESMA35-36-2319 | 2 Jul 2021; apply 31 Dec 2021 | https://eba.europa.eu/activities/single-rulebook/regulatory-activities/internal-governance/joint-esma-and-eba-guidelines-assessment-suitability-members-management-body | In force. A CRD VI revision was consulted on in 2026; no final version found | opened |
| AML/KYC | Anti-Money Laundering Regulation (AMLR); AMLA Regulation | European Parliament and Council | Regulation (EU) 2024/1624; Regulation (EU) 2024/1620 | OJ 19 Jun 2024. AMLR application date **unverified** (believed 10 Jul 2027) | https://www.amla.europa.eu/about-amla_en | Final, not yet applicable | seen |
| Payments | Instant Payments Regulation (verification of payee) | European Parliament and Council | Regulation (EU) 2024/886 | 13 Mar 2024. Verification-of-payee date **unverified** | https://www.ecb.europa.eu/paym/integration/retail/instant_payments/html/index.en.html | In force | seen |
| Payments | Payment Services Regulation and PSD3 | European Parliament and Council | 2023/0210(COD); 2023/0209(COD) | Final act signature listed 16 Dec 2026 | https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2023/0210(COD) | Adopted, not yet published in the OJ. Application dates and fraud-refund provisions **unverified** | opened (procedure file) |

**Status notes to carry into the outline.**

- **The AI Act delay is now law.**
  - Regulation (EU) 2026/1744 entered into force on 27 July 2026. Annex III high-risk
    obligations, including creditworthiness scoring of natural persons, now apply from
    2 December 2027.
  - The Commission's proposal had linked the dates to the availability of standards. The
    adopted text uses fixed dates.
  - Secondary sources say the substance of the high-risk requirements is unchanged. The
    jurisdiction's verifiers should check that against the consolidated text.
- **The wider Digital Omnibus is still a proposal.** COM(2025) 837 covers GDPR changes,
  breach notification and a single entry point for DORA reporting. DORA incident reporting
  is unchanged for now.
- **DORA oversight of critical providers is operational.** The second designation list
  was published on 16 December 2026. The ESAs' frontier-AI statement says AI risks are
  being added to the oversight methodology.
- **Outsourcing guidelines are being replaced.** The EBA's new non-ICT third-party
  guidelines will replace EBA/GL/2019/02 once they apply. ICT arrangements, including AI
  model and cloud providers, are under DORA arts 28–30.
- **CCD2 has applied since 20 November 2026**, through national law. Firms need to check
  each member state's transposition.
- **Retail Investment Strategy is uncertain.** One law-firm source reports that the
  European Parliament rejected the MiFID II amending directive in November 2026. This is
  **unverified** against EP or Council sources.

## 3. Proposed chapter outline (mirrors *Governance & Risk*)

| UK chapter | EU chapter | Change |
|---|---|---|
| GOV-1 AI Agents Meet Banking Reality | GOV-1 AI Agents Meet EU Financial Services | Light adaptation |
| GOV-2 The UK Regulatory Landscape | GOV-2 The EU Landscape: the AI Act, DORA, GDPR, CRD/CRR, MiFID II, the ESAs, the ECB/SSM and national competent authorities | Replace |
| GOV-3 The Governance-First Philosophy (SM&CR) | GOV-3 Governance-First under CRD fit-and-proper rules and the joint EBA and ESMA suitability guidelines, with national regimes (for example Ireland's SEAR) noted | Replace the accountability sections |
| GOV-4 Model Risk Management (SS1/23) | GOV-4 The AI Act High-Risk Regime for Credit (arts 9–15), with EBA loan-origination model expectations and the ECB internal-models guide | Replace |
| GOV-5 Operational Resilience (PS21/3) | GOV-5 DORA: ICT Risk, Incident Reporting and Resilience Testing | Replace |
| GOV-6 Outsourcing and Third-Party Risk (SS2/21) | GOV-6 DORA Third-Party Risk, the Register of Information and Critical ICT Providers, plus the EBA non-ICT guidelines | Replace |
| GOV-7 Privacy and Data Protection | GOV-7 GDPR Article 22 after *SCHUFA* and *Dun & Bradstreet* | Replace |
| GOV-8 Consumer Duty Implementation | GOV-8 Conduct for Agents: CCD2 creditworthiness, MiFID II suitability and AI Act art. 50 transparency | Replace |
| GOV-9 to GOV-11 Controls, Observability, Monitoring | Same, mapped to AI Act logging (art. 12) and human oversight (art. 14) | Light adaptation |
| GOV-12 Case Study: Payment Agent | GOV-12 Payment Agent under PSD2/PSR, strong customer authentication and verification of payee | Replace the regulatory sections |
| GOV-13 Case Study: KYC Agent | GOV-13 KYC Agent under AMLD/AMLR and AMLA | Replace |
| GOV-14 Lessons for Governance Teams | GOV-14 | Carry over |
| GOV-15 The Regulatory Road Ahead | GOV-15: AI Act high-risk from Dec 2027, AMLR from 2027, PSR/PSD3 and the wider Digital Omnibus | Replace |

**Annexes needed to *Architecture & Strategy* and *Implementation & Operations*.**

- **ARC-EU-1 AI Act conformity architecture.** Cover risk management, data governance,
  logging, human oversight and post-market monitoring (ARC-3, ARC-5 and ARC-11).
- **ARC-EU-2 DORA register of information and exit planning** for model and cloud providers
  (ARC-12 and ARC-19).
- **ARC-EU-3 Data transfers and residency.** Cover GDPR chapter V for model providers (ARC-7).
- **IMP-EU-1 Incident runbooks.** Cover DORA major-incident reporting and GDPR 72-hour
  breach notification (IMP-20).
- **IMP-EU-2 AI Act technical documentation and logging templates** (IMP-16 and IMP-17).
- **IMP-EU-3 Article 22 explanations.** Show how to generate meaningful information about
  the logic involved (IMP-8 and IMP-12).

## 4. What carries over and what does not

**Carries over:**

- the governance-first philosophy, tiered intensity and the control framework;
- observability and monitoring;
- the lessons chapter;
- *Architecture & Strategy* and *Implementation & Operations*. EU GDPR and UK GDPR are close enough that much of ARC-7 and IMP-9 carries over
  with re-citation.

**Does not carry over:**

- **Model risk.** There is no EU-wide general model-risk supervisory statement like
  SS1/23. The AI Act sets binding product-style obligations instead.
- **Accountability.** There is no SM&CR equivalent at EU level.
- **Consumer protection.** There is no Consumer Duty. Conduct rules are product-specific.
- **Fraud reimbursement.** There is no APP-fraud reimbursement in force. PSR rules on
  impersonation fraud are adopted but not yet applicable.
- **National variation.** Transposition (CCD2) and national supervisory practice need
  national annexes.

## 5. Practitioners wanted

- An **AI Act compliance lead at an EU bank**, preparing creditworthiness models for
  December 2027.
- A **DORA programme lead or ICT third-party risk manager**.
- An **SSM bank model-risk or internal-model validation lead**.
- A **GDPR data protection officer or privacy counsel** with credit-scoring experience.
- A **consumer-credit compliance manager**, covering national CCD2 transposition, ideally
  from several member states.
- A **MiFID II suitability specialist**.
- An **AML compliance officer** preparing for AMLR.
- **Payments counsel** following PSR/PSD3.

**Jurisdiction editor profile.** An EU financial-regulation lawyer or senior compliance
professional who is comfortable with EUR-Lex, ESA guidelines and the SSM. Ideally they
can recruit national co-editors for member-state annexes.

## 6. First good issues

1. **Re-verify the AI Act application dates.** Check the consolidated text of
   Regulation (EU) 2024/1689 as amended by 2026/1744, and replace the **unverified**
   markers in §2.
2. **Confirm the DORA incident-reporting deadlines** (initial, intermediate and final)
   from Delegated Regulation (EU) 2025/301, with article citations.
3. **Confirm the AMLR application date and the verification-of-payee date** from EUR-Lex.
4. **Verify the Retail Investment Strategy outcome** (November 2026) on European
   Parliament or Council sources.
5. **Record PSR/PSD3 publication details.** Once published, record the OJ references,
   application dates and impersonation-fraud refund provisions.
6. **Quote CCD2 article 18** on automated processing and human intervention, with a
   EUR-Lex citation.
7. **Find the current version and date of the ECB guide to internal models.**
