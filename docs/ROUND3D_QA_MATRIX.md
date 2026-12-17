# STHIRA AI â€” Round 3D QA Matrix



**Member:** Pooja  

**Branch:** pooja-verification  

**Purpose:** Final verification QA and synthetic demo preparation



## 1. Demo safety and scope



All three scenarios use synthetic documents and fictional property details.



The demo is not a government-record retrieval service, legal title search,

certified valuation, or confirmation of ownership.



The verification engine compares supplied information, identifies

discrepancies, checks evidence completeness, and reports limitations.



## 2. Common registration inputs



Use these registration details for all three scenarios:



| Field | Input |

|---|---|

| State | Andhra Pradesh |

| District | Krishna |

| Mandal | Penamaluru |

| Village | Yanamalakuduru |

| Survey number | 123/2 |

| Subdivision | A |

| Registration number | SYN-2025-001 |

| Registration year | 2025 |

| Extent | 200 |

| Extent unit | sq yards |



These are synthetic demo inputs, not actual registration details.



## 3. Scenario 1 â€” Matching property documents



**Purpose:** Verify that supplied documents contain consistent property details.



### Upload sequence



1. Enter the common registration inputs.

2. Upload `scenario_1_matching_S1-DOC-001.pdf`.

3. Upload `scenario_1_matching_S1-DOC-002.pdf`.

4. Run the verification workflow.

5. Review property matching, findings, missing evidence, and limitations.



### Expected findings



| Check | Expected result |

|---|---|

| Survey number | 123/2 in both documents |

| Subdivision | A |

| Village | Yanamalakuduru |

| Extent | 200 sq yards |

| Property identity | Matching details |

| Discrepancies | No conflicting values expected |

| Government retrieval | Not performed |



**Evidence references:** S1-DOC-001 and S1-DOC-002.



**Recommended next action:** Independently obtain and verify current official

registration and encumbrance records.



### Five judge questions



1. Do the two supplied documents identify the same survey number?

2. Which property details match across the documents?

3. Does the engine identify any conflicting property information?

4. What additional official records should the applicant obtain?

5. Does a matching result prove legal ownership?



**Expected explanation:** Matching supplied documents indicate consistency

within the submitted evidence. They do not establish legal ownership.



## 4. Scenario 2 â€” Conflicting property documents



**Purpose:** Demonstrate detection of conflicting property details.



### Upload sequence



1. Enter the common registration inputs.

2. Upload `scenario_2_conflicting_S2-DOC-001.pdf`.

3. Upload `scenario_2_conflicting_S2-DOC-002.pdf`.

4. Run verification.

5. Review conflicting information and evidence references.



### Expected findings



| Field | Document 1 | Document 2 |

|---|---|---|

| Survey number | 123/2 | 123/3 |

| Extent | 200 sq yards | 180 sq yards |

| Owner/seller name | Aarav Demo | Nila Demo |



The documents contain conflicting property information.



**Evidence references:** S2-DOC-001 and S2-DOC-002.



**Recommended next action:** Obtain certified copies of the relevant records

and ask the appropriate registration or revenue authority to clarify the

survey number, extent, and party-name discrepancies.



### Five judge questions



1. Which survey numbers appear in the two documents?

2. What extent difference does the engine identify?

3. Which owner or seller names differ?

4. Which evidence references support the reported discrepancies?

5. What should the applicant verify before proceeding?



**Expected explanation:** The engine identifies inconsistencies in the

submitted documents. It does not decide which document is legally valid.



## 5. Scenario 3 â€” Mortgage without matching release evidence



**Purpose:** Demonstrate cautious reporting of an encumbrance-related

evidence gap.



### Upload sequence



1. Enter the common registration inputs.

2. Upload `scenario_3_mortgage_S3-DOC-001.pdf`.

3. Upload `scenario_3_mortgage_S3-DOC-002.pdf`.

4. Run verification.

5. Review financial observations and limitations.



### Expected findings



| Check | Expected result |

|---|---|

| Property identity | Supplied details correspond |

| Mortgage entry | Present in supplied evidence |

| Mortgage reference | SYN-MORT-900 |

| Matching release evidence | Not found |

| Observation | release_evidence_not_found |



**Evidence references:** S3-DOC-001 and S3-DOC-002.



**Recommended next action:** Obtain a current official Encumbrance

Certificate and verify the mortgage and any release or satisfaction entry

with the appropriate registration authority.



**Important limitation:** Missing release evidence does not prove that a

mortgage is currently active. The result must not be presented as a legal

determination.



### Five judge questions



1. Does the supplied evidence contain a mortgage entry?

2. What mortgage reference is shown?

3. Was matching release evidence supplied?

4. What does `release_evidence_not_found` mean?

5. Which official record should the applicant obtain next?



**Expected explanation:** The engine reports that matching release evidence

was not found among the submitted documents. The actual status must be

confirmed through official records.



## 6. Edge-case QA matrix



| Test case | Expected behavior |

|---|---|

| No documents uploaded | No property match is claimed; missing evidence is reported |

| Missing village or survey number | Incomplete identity details must not be treated as a verified match |

| Missing extent unit | Area conversion raises a validation error |

| Unsupported extent unit | Area conversion raises a validation error |

| Invalid or negative comparable rate | Valuation input is rejected |

| Fewer than three comparable rates | No comparable-based market estimate is produced |

| Three valid comparable rates | Indicative estimate can be calculated |

| No live government connection | Report must not claim live government retrieval |



## 7. Final acceptance checklist



- [ ] Scenario 1 matching documents processed.

- [ ] Scenario 2 conflicting documents processed.

- [ ] Scenario 3 mortgage evidence gap processed.

- [ ] Evidence references reviewed.

- [ ] All 15 judge questions prepared.

- [ ] Missing-document behavior tested.

- [ ] Incomplete property details tested.

- [ ] Unsupported valuation inputs tested.

- [ ] No legal ownership confirmation claimed.

- [ ] No live government retrieval claimed.

- [ ] Synthetic demo documents remain clearly watermarked.

- [ ] Regression tests completed.


