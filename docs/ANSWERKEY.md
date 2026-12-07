# Healthcare Quest — Answer Key

Complete answer key for all 30 questions in `data/questions.json`, organized by module.

> `answer` in the JSON is a **0-based index** into the `options` array. Correct answer text is shown in **bold** below.
>
> **Badge note:** answering all 30 correctly (first try or via retry mode) earns Bronze, Silver, and all 5 module badges. Gold (40 correct) is currently not attainable with this 30-question bank, since correct answers count once per distinct question.

---

## Module 1: Healthcare Foundations (Q1–6)

| # | Question | Correct Answer | Explanation |
|---|----------|---------------|-------------|
| 1 | What is the basic principle on which insurance works? | **Risk-sharing across a large group** | A large group pools premiums; losses of the few are covered from the pool. |
| 2 | Which is NOT one of the five necessary conditions for insurance to operate successfully? | **Guaranteed profit for the insurer** | The five conditions: Uncertainty of Loss, Measurability of Loss, Large number of insured, Significant size of potential loss, Equitable sharing. |
| 3 | Who are 'Producers' in the healthcare insurance ecosystem? | **Agents, Brokers, and Sales Executives** | They sell and service health insurance plans on behalf of payers. |
| 4 | What does 'Covered Lives' refer to? | **Members and their dependants** | Anyone covered under the insurance policy. |
| 5 | What is an Explanation of Benefits (EOB)? | **A statement from the insurer showing benefits payable, deductible, co-pay, and co-insurance** | Sent by the insurance carrier — not a hospital bill. |
| 6 | Which year did Blue Cross Plans for hospital reimbursement first emerge? | **1929** | Blue Shield Plans (physician reimbursement) came in 1939. |

## Module 2: Managed Care Plans (Q7–12)

| # | Question | Correct Answer | Explanation |
|---|----------|---------------|-------------|
| 7 | In an HMO, care is coordinated through which primary point of contact? | **The Primary Care Physician (PCP)** | The PCP manages all referrals to specialists. |
| 8 | Which plan type offers two benefit levels without requiring a PCP referral? | **PPO** | Lower costs in-network, higher out-of-pocket outside it; no referral needed. |
| 9 | What is a POS (Point-of-Service) plan best described as? | **A hybrid of HMO and PPO** | PCP required for in-network care (like HMO); out-of-network allowed at higher cost (like PPO). |
| 10 | Which government-sponsored plan covers military personnel and their families? | **Tricare** | Medicare = seniors 65+, Medicaid = low income, SCHIP = children. |
| 11 | In a Three-Tier pharmacy plan, which drug type carries the HIGHEST copayment? | **Non-formulary drugs** | Generic = lowest, Branded = medium, Non-formulary = highest copay. |
| 12 | What does 'Capitation' mean in provider contracting? | **A fixed income paid per member per month regardless of visits** | PMPM payment model — paid whether or not the member visits. |

## Module 3: Claims & Cost Sharing (Q13–18)

| # | Question | Correct Answer | Explanation |
|---|----------|---------------|-------------|
| 13 | What is a 'deductible' in health insurance? | **The annual minimum out-of-pocket expense a member must pay before coverage kicks in** | Paid first, annually, before the plan starts covering costs. |
| 14 | What does 'Coinsurance' mean? | **The percentage of medical expenses an insured must pay for covered services** | e.g., 20% coinsurance = you pay 20%, insurer pays 80%, after deductible. |
| 15 | What is the purpose of Coordination of Benefits (COB)? | **To avoid duplicate benefits when a person is covered by two or more plans** | Determines which plan pays first (primary) and second (secondary). |
| 16 | Dermatologist bills $3,000 but usual and customary charge is $2,500 — how much does the payer pay? | **$2,500 (usual and customary charge)** | Payers reimburse usual & customary rates, not billed amounts. |
| 17 | What does 'Maximum Out-of-Pocket' refer to? | **The largest amount a member is responsible for in one calendar year** | Once reached, insurer covers 100% of covered costs for the rest of the year. |
| 18 | What is a Clearinghouse in healthcare EDI? | **A public/private entity that converts provider data into the correct format for each health plan** | Translates between provider data and each plan's required EDI format. |

## Module 4: HIPAA & Compliance (Q19–24)

| # | Question | Correct Answer | Explanation |
|---|----------|---------------|-------------|
| 19 | What does HIPAA stand for? | **Health Insurance Portability and Accountability Act** | Governs portability, privacy, security, EDI standards, administrative simplification. |
| 20 | Under HIPAA Title I, how long can a preexisting condition exclusion be imposed? | **12 months (18 months for late enrollees)** | Prior coverage credits reduce this exclusion period. |
| 21 | Which HIPAA title deals with Administrative Simplification? | **Title II** | Covers EDI transaction standards, privacy rules, and security regulations for PHI. |
| 22 | What does COBRA allow employees to do after a qualifying event? | **Continue their group health insurance coverage for a period of time** | Up to 18 months (36 months for dependants in some cases). |
| 23 | Under COBRA, what is the maximum additional administrative fee? | **2%** | Added on top of the premium the member must pay. |
| 24 | Which law prohibits physicians from referring patients to agencies in which they have a financial interest? | **Stark's Law (Ethics in Patient Referral Act)** | 1989 law guarding against self-referral conflicts of interest. |

## Module 5: Quality & Operations (Q25–30)

| # | Question | Correct Answer | Explanation |
|---|----------|---------------|-------------|
| 25 | What percentage of healthcare costs are considered avoidable per utilization management data? | **70%** | Also: 12% of hospitalizations are avoidable via preventive care and wellness programs. |
| 26 | What is the role of a 'Case Manager' assigned by a payer? | **To coordinate care for members with complex/special healthcare needs** | Single point of contact across all specialists and providers involved. |
| 27 | Which accreditation body produces the HEDIS framework? | **NCQA** | National Committee for Quality Assurance — measures health plan performance. |
| 28 | What is 'Credentialing' in network management? | **Verifying a provider's licensure, education, training, and disciplinary history before contracting** | Required before a provider joins the network. |
| 29 | How often must providers typically undergo re-credentialing? | **Once every 2 or 3 years** | Continuous monitoring ensures providers maintain qualifications. |
| 30 | What is 'Disease Management' in utilization management? | **A coordinated system of preventive, diagnostic, and therapeutic care over an extended period for chronic conditions** | Focuses on long-term management, not just individual episodes. |

---

## Quick Reference — Key Terms

| Term | One-line definition |
|------|---------------------|
| Premium | Regular payment to maintain coverage |
| Deductible | Annual amount you pay first, before insurance pays |
| Co-pay | Fixed dollar amount paid per visit |
| Coinsurance | Your % share of costs after the deductible |
| Maximum Out-of-Pocket | Annual cap on member spending; insurer pays 100% after |
| EOB | Insurer's statement breaking down claim payment |
| COB | Rules for when two plans cover the same person |
| HMO | PCP required; in-network only |
| PPO | No referral needed; two benefit tiers (in/out of network) |
| POS | HMO + PPO hybrid |
| Capitation | Fixed per-member-per-month payment to provider |
| Covered Lives | Members + dependants on a policy |
| Producers | Agents, brokers, sales executives who sell plans |
| Clearinghouse | Converts provider data to each plan's EDI format |
| HIPAA | Health Insurance Portability and Accountability Act |
| COBRA | Continue group coverage after a qualifying event (+2% max admin fee) |
| Stark's Law | Prohibits self-referral to financially-interested entities |
| Credentialing | Verifying provider qualifications before contracting |
| Re-credentialing | Every 2–3 years |
| HEDIS / NCQA | Quality measurement framework / its accrediting body |
| Case Manager | Coordinates care for members with complex needs |
| Disease Management | Long-term coordinated care for chronic conditions |
