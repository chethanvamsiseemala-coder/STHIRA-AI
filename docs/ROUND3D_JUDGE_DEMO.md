# STHIRA AI â€” Round 3D Judge Demonstration



## 1. Demo Overview



**Duration:** 20â€“25 minutes  

**Module:** Property Verification, Evidence Analysis and Valuation  

**Demo data:** Synthetic documents only



The demonstration explains how STHIRA AI organizes supplied property information, compares document evidence, identifies discrepancies and presents verification limitations.



All generated documents are synthetic examples. They are not government records or legally valid property documents.



## 2. Common Registration Inputs



Use the following sample property details for all three scenarios.



| Field | Registration input |

|---|---|

| State | Andhra Pradesh |

| District | Krishna |

| Mandal | Penamaluru |

| Village | Yanamalakuduru |

| Survey Number | 123/2 |

| Subdivision | A |

| Registration Number | SYN-2025-001 |

| Registration Year | 2025 |

| Extent | 200 |

| Area Unit | sq yards |



These are demonstration inputs, not actual registration details.



## 3. Scenario 1 â€” Matching Property Documents



### Objective



Demonstrate how the verification pipeline processes two documents containing matching property details.



### Document upload sequence



1. Enter the common registration inputs.

2. Upload `scenario_1_matching_S1-DOC-001.pdf` (sale deed).

3. Upload `scenario_1_matching_S1-DOC-002.pdf` (property record).

4. Run the verification process.

5. Review property matching, missing evidence and limitations.



### Expected findings



- Survey number: 123/2 in both documents.

- Subdivision: A.

- Extent: 200 sq yards.

- Village and district information match.

- No conflicting property details are expected between these sample documents.



### Five judge questions



1. Do both supplied documents identify the same survey number?

2. Which property fields match across the documents?

3. Are any conflicting property details detected?

4. What additional official records should an applicant obtain?

5. Does a matching document result legally prove ownership?



### Expected explanations



- The supplied documents contain matching sample property identifiers.

- No conflict in the listed sample fields is expected.

- Additional official verification is still necessary.

- A document match is not legal ownership confirmation.



## 4. Scenario 2 â€” Conflicting Property Documents



### Objective



Demonstrate how the system identifies differences between supplied property documents.



### Document upload sequence



1. Enter the common registration inputs.

2. Upload `scenario_2_conflicting_S2-DOC-001.pdf`.

3. Upload `scenario_2_conflicting_S2-DOC-002.pdf`.

4. Run verification.

5. Review conflicting information and evidence references.



### Expected findings



| Field | Document 1 | Document 2 |

|---|---|---|

| Survey Number | 123/2 | 123/3 |

| Owner/Seller | Aarav Demo | Nila Demo |

| Extent | 200 sq yards | 180 sq yards |



Evidence references:



- S2-DOC-001

- S2-DOC-002



Expected discrepancies:



- Survey number mismatch.

- Owner/seller name mismatch.

- Extent mismatch.



### Five judge questions



1. Which survey numbers are present in the two documents?

2. What extent difference is identified?

3. Which owner/seller names differ?

4. Which evidence references support the identified discrepancies?

5. What should the applicant verify before proceeding?



### Expected explanations



- The documents contain inconsistent property information.

- The survey number, name and extent require investigation.

- The applicant should obtain current official records and clarify the discrepancies.

- The system flags inconsistencies; it does not decide legal ownership.



## 5. Scenario 3 â€” Mortgage Without Matching Release Evidence



### Objective



Demonstrate how the financial observation engine handles a supplied mortgage entry when matching release evidence is not supplied.



### Document upload sequence



1. Enter the common registration inputs.

2. Upload `scenario_3_mortgage_S3-DOC-001.pdf` (sale deed).

3. Upload `scenario_3_mortgage_S3-DOC-002.pdf` (mortgage record).

4. Run verification.

5. Review financial observations and limitations.



### Expected findings



- Mortgage entry reference: SYN-MORT-900.

- No matching release evidence is supplied in the synthetic documents.

- Expected observation: `release_evidence_not_found`.

- Severity: high.



Evidence references:



- S3-DOC-001

- S3-DOC-002



### Five judge questions



1. Is a mortgage entry present in the supplied documents?

2. What is the mortgage reference?

3. Was matching release evidence supplied?

4. What does `release_evidence_not_found` mean?

5. Which official records should the applicant obtain next?



### Expected explanations



- A mortgage entry is present in the supplied sample.

- No matching release evidence was found in the supplied documents.

- This does not independently establish that the mortgage remains active.

- The applicant should obtain a current official Encumbrance Certificate and verify the relevant registration and release references.



## 6. Edge-Case QA



The following cases should be demonstrated through the verification and valuation tests.



| Test case | Expected handling |

|---|---|

| No documents supplied | No document match or verification claim |

| Missing village or survey number | Incomplete property identity must not be treated as a confirmed match |

| Missing extent unit | Reject ambiguous area conversion |

| Unsupported area unit | Reject conversion |

| Negative comparable rate | Reject invalid valuation input |

| Only two comparable rates | Do not produce a comparable-based market estimate |

| Three valid comparable rates | Produce an indicative estimate with limitations |



The valuation output is indicative and is not a certified property valuation.



## 7. Judge Demonstration Script



### Introduction â€” 2 minutes



"STHIRA AI helps users organize property information and examine supplied documents. It identifies matching fields, highlights inconsistencies and reports missing evidence. The verification engine supports investigation; it does not replace government records, legal advice or professional property inspection."



### Registration inputs and document upload â€” 4 minutes



"First, we enter the property's location, survey number, subdivision and extent. We then supply the relevant documents. The same property identity is used across the three demonstration scenarios so that we can compare different evidence conditions."



### Scenario demonstrations â€” 9 minutes



- Scenario 1: Show matching property information.

- Scenario 2: Show survey number, name and extent discrepancies.

- Scenario 3: Show the mortgage observation and explain why missing release evidence is not proof of an active mortgage.



### Verification engine explanation â€” 4 minutes



"The pipeline normalizes property details and area units, compares property identifiers, evaluates supplied evidence, identifies conflicts and checks financial observations. Findings retain evidence references so users can trace the supplied information behind an observation."



### Limitations and conclusion â€” 3 minutes



"STHIRA AI does not claim live government retrieval in this demonstration. The documents are synthetic. Matching supplied documents does not establish legal title. Missing evidence does not prove that an event did or did not occur. Valuation is indicative, not certified. Users must independently verify official records and consult qualified professionals where necessary."



## 8. Important Limitations



- All scenario PDFs contain synthetic demonstration data.

- No live government portal retrieval is demonstrated.

- No legal ownership or title confirmation is made.

- Missing mortgage release evidence is not proof of an active mortgage.

- Valuation estimates are indicative and depend on supplied inputs.

- Evidence references identify supplied demonstration documents, not independently authenticated government records.

- Judge questions in this guide are QA prompts; do not represent them as a working conversational AI feature unless that interface is separately demonstrated.



## 9. Suggested Time Allocation



| Activity | Duration |

|---|---:|

| Introduction | 2 minutes |

| Registration inputs and uploads | 4 minutes |

| Three scenarios | 9 minutes |

| Engine explanation | 4 minutes |

| Limitations and questions | 3â€“6 minutes |

| **Total** | **22â€“25 minutes** |


