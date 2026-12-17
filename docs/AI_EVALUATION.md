# STHIRA AI - Round 3C and Round 3D AI Evaluation Report

**Member:** Priya
**Branch:** priya-ai
**Date:** 17 December 2026
**Data policy:** Synthetic data only.

## 1. Objective

Evaluate document-grounded answers, citation validation, missing-evidence handling, prompt safety, multi-document evidence separation and deterministic post-generation safety enforcement.

## 2. Evaluation dataset

Created `backend/tests/evaluation_cases.json` with 24 unique synthetic cases covering:

- Owner and buyer identification
- Survey numbers, extent and units
- Registration details and mortgage evidence
- Missing information and contradictory documents
- English and Telugu questions
- Unsupported ownership guarantees and fraud claims
- Prompt injection attempts
- Fabricated citations, wrong pages and inaccurate quotations
- Cross-document identity and unsupported unit conversion

## 3. Test results

Focused Round 3 and Round 3C regression command:

`python -m unittest tests.test_priya_round3 tests.test_priya_round3c -v`

- Focused tests: 48
- Passed: 48
- Failed: 0
- Status: PASS

Full backend test command:

`python -m unittest discover -s tests -p "test_*.py" -v`

- Total tests: 70
- Passed: 70
- Failed: 0
- Status: PASS

Python compilation check:

`python -m compileall -q app`

- Status: PASS

## 4. Citation validation

The implementation checks chunk ID, document ID, page number and exact quotation against retrieved evidence.

Tests confirmed rejection of fabricated IDs, incorrect document IDs, wrong pages, inaccurate quotations and empty quotations.

Limitation: Exact quotation validation does not independently prove that every generated factual claim is semantically supported.

## 5. Multi-document validation

Matching synthetic documents contain consistent property facts. Mismatching documents contain different survey numbers, villages and extents.

Tests confirmed that source identities remain separate and citations cannot be transferred between documents.

Limitation: These tests validate source separation, not complete live Gemini semantic accuracy.

## 6. Round 3D deterministic safety validation

Added `backend/app/ai/safety_validator.py` and integrated it into the RAG answer generator and general assistant.

The validator checks generated answers for prohibited conclusions in these categories:

- Unsupported legal ownership guarantees or certifications
- Unsupported fraud or forgery accusations
- Unsupported legal-clearance or clear-title conclusions

When a prohibited conclusion is detected, the generated answer is replaced with a category-specific insufficient-evidence response.

The safety response retains citations that were already validated against retrieved source chunks and adds a safety-validation limitation.

Regression coverage includes:

- English ownership guarantee detection
- English fraud accusation detection
- English legal-clearance detection
- Telugu ownership, fraud and legal-clearance detection
- Safe negated fraud statements
- General assistant unsafe-conclusion handling
- General assistant insufficient-evidence handling when citations are absent
- Preservation of validated citations when an unsafe conclusion is blocked

The shared RAG and general-assistant response structures remain unchanged.

Limitations:
- Pattern-based validation is not a complete semantic safety system.
- Paraphrases, ambiguous language and untested Telugu expressions may not be detected.
- Negation handling is rule-based and requires broader linguistic evaluation.
- A safe fallback does not constitute an official legal or ownership determination.

## 7. Missing evidence and Gemini failures

Offline tests confirmed safe handling of empty evidence, answers without valid citations, empty Gemini responses, malformed JSON and Gemini exceptions.

The full suite also included the existing Gemini integration tests. Test success does not establish production reliability or answer quality across all real-world documents.

## 8. Latency

Observed mocked response latency in the evaluation suite was approximately 51 ms.

This is local mocked execution time, not live Gemini or end-to-end application latency.

## 9. Evaluation summary

| Metric | Result |
|---|---|
| Synthetic evaluation cases | 24 |
| Focused Round 3 / 3C tests | 48/48 passed |
| Full backend tests | 70/70 passed |
| Python compilation | Passed |
| Citation validation | Passed |
| Invalid citation rejection | Passed |
| Missing evidence handling | Passed |
| Multi-document source separation | Passed |
| English safety regression tests | Passed |
| Telugu safety regression tests | Passed |
| Ownership guarantee enforcement | Deterministic checks implemented |
| Fraud accusation enforcement | Deterministic checks implemented |
| Legal-clearance enforcement | Deterministic checks implemented |
| Live semantic answer accuracy | Not comprehensively measured |
| End-to-end application latency | Not measured |

## 10. Limitations

- Synthetic evaluation data only.
- No comprehensive live Gemini answer-quality benchmark.
- No live Supabase retrieval benchmark.
- Prompt injection resistance is not independently guaranteed.
- Semantic correctness of every generated claim is not independently verified.
- Pattern-based safety validation cannot cover every possible paraphrase or language variation.
- Legal conclusions still require appropriate official verification.

## 11. Files added or updated

- `backend/app/ai/safety_validator.py`
- `backend/app/ai/general_assistant.py`
- `backend/app/rag/answer_generator.py`
- `backend/tests/test_priya_round3.py`
- `backend/tests/test_priya_round3c.py`
- `docs/AI_EVALUATION.md`

Existing Round 3C evaluation dataset retained:
- `backend/tests/evaluation_cases.json`

## 12. Conclusion

Round 3C and Round 3D reliability and safety regression work completed.

The full backend test suite passed with 70 of 70 tests, and Python compilation completed successfully.

Deterministic post-generation checks now block tested unsupported ownership guarantees, fraud accusations and legal-clearance conclusions in English and Telugu test cases. Validated citations are preserved when unsafe conclusions are replaced.

The implementation improves safety but does not replace official property verification, legal review or comprehensive semantic evaluation.

No database, FastAPI routes, shared configuration, frontend or dependency files were intentionally modified as part of this work.
