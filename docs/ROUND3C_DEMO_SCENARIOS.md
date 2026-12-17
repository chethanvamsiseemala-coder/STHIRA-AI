
# STHIRA AI — Round 3C Demo Scenarios

## Purpose

This document describes three synthetic property-investigation scenarios used to test the existing STHIRA AI verification pipeline.

**Important:** All documents and property details in this demo are synthetic. They are not actual registration records, legal documents, or evidence of ownership. No live government verification is performed.

## Common property registration input

The following registration input is used for all three scenarios:

| Field | Value |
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

## Scenario 1 — Matching property documents

**Purpose:** Demonstrate successful matching when supplied property documents contain consistent property identifiers and extent.

Documents:
- `S1-DOC-001` — Synthetic sale deed.
- `S1-DOC-002` — Synthetic property record.

Expected findings:
- Both documents should match the registration input.
- No survey-number or extent conflicts should be reported.
- No comparison findings are expected.

Observed pipeline results:
- Property matching statuses: `verified_match`, `verified_match`.
- Finding fields: none.

Recommended actions:
- Continue applicable government verification through official channels.
- Review original documents and supporting evidence.
- Obtain qualified legal review before relying on the documents.

Sample AI chat questions:
1. Do these two documents describe the same property?
2. Which property identifiers were compared?
3. Are there any missing documents I should collect?
4. What official checks should I complete next?

Generated PDFs:
- `scenario_1_matching_S1-DOC-001.pdf`
- `scenario_1_matching_S1-DOC-002.pdf`

## Scenario 2 — Conflicting survey number, owner and extent

**Purpose:** Demonstrate detection of conflicting property identifiers and party details.

Documents:
- `S2-DOC-001` — Synthetic sale deed with survey number 123/2, owner/seller Aarav Demo and extent 200 sq yards.
- `S2-DOC-002` — Synthetic property record with survey number 123/3, owner/seller Nila Demo and extent 180 sq yards.

Expected findings:
- Survey-number conflict.
- Extent conflict.
- Different owner name.
- Different seller name.
- A document-level property matching discrepancy.

Observed pipeline results:
- Property matching statuses: `verified_match`, `discrepancy`.
- Finding fields: `survey_number`, `extent`, `owner_name`, `seller_name`.

Recommended actions:
- Compare the original registered documents.
- Verify the survey number and subdivision against official records.
- Confirm the extent and measurement units.
- Verify party names using appropriate identity and registration records.
- Obtain professional legal review before proceeding.

Sample AI chat questions:
1. Why was the second document marked as a discrepancy?
2. Which survey numbers are inconsistent?
3. How much does the recorded extent differ?
4. Which owner and seller names differ?
5. What original documents should I verify?

Generated PDFs:
- `scenario_2_conflicting_S2-DOC-001.pdf`
- `scenario_2_conflicting_S2-DOC-002.pdf`

## Scenario 3 — Mortgage without supplied release evidence

**Purpose:** Demonstrate detection of a mortgage entry for which matching release evidence was not supplied.

Documents:
- `S3-DOC-001` — Synthetic sale deed.
- `S3-DOC-002` — Synthetic mortgage record with reference `SYN-MORT-900`.

Expected finding:
- Category: `encumbrance`.
- Field: `mortgage_release`.
- Status: `release_evidence_not_found`.
- Severity: `high`.

Observed pipeline result:
- Both documents matched the supplied property registration input.
- A mortgage-release evidence finding was generated.
- The finding identifies `S3-DOC-002` as its evidence source.

Important interpretation:

The absence of matching release evidence in the supplied documents does not establish that the mortgage remains active.

Recommended actions:
- Obtain an up-to-date encumbrance certificate.
- Verify the mortgage and any release references with the registration authority.
- Have title continuity and unresolved legal issues reviewed by a qualified professional.

Sample AI chat questions:
1. Why was mortgage-release evidence not found?
2. Which document contains the mortgage entry?
3. What is the mortgage reference?
4. Does this result prove that the mortgage is still active?
5. Which official records should I obtain to clarify the mortgage status?

Generated PDFs:
- `scenario_3_mortgage_S3-DOC-001.pdf`
- `scenario_3_mortgage_S3-DOC-002.pdf`

## Generated artifacts

All generated files are located in:

`demo_artifacts/round3c/`

Files:
- Six synthetic PDF documents.
- `round3c_demo_results.json` — machine-readable manifest containing scenario inputs, expected results and actual pipeline results.

Every generated PDF carries the watermark:

`SYNTHETIC DEMO DATA — NOT A LEGAL RECORD`

## How to regenerate the demos

From the repository root, activate the project virtual environment and run:

```powershell
$env:PYTHONPATH = "$PWD\backend;$PWD"
python -m backend.demo.round3c_demo
```

## How to run the Round 3C tests

```powershell
$env:PYTHONPATH = "$PWD\backend;$PWD"
python -m unittest backend.tests.test_pooja_round3c -v
```

## Scope and limitations

- Existing verification engines and pipeline are reused.
- No shared API routes, database files, authentication or frontend files are modified.
- No live government retrieval is claimed.
- Document matching does not establish legal ownership.
- Synthetic data is used exclusively for demonstration and testing.
- Missing evidence is not proof of fraud, an active mortgage or invalid ownership.
- Property valuation, if returned by the pipeline, is indicative and not a formal valuation.
