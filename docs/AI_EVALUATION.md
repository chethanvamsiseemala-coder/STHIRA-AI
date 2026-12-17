# STHIRA AI — Round 3C AI Evaluation Report

**Member:** Priya  
**Branch:** priya-ai  
**Date:** 17 December 2026  
**Data policy:** Synthetic data only.

## 1. Objective

Evaluate document-grounded answers, citation validation, missing-evidence handling, prompt safety and multi-document evidence separation using offline tests and synthetic PDFs.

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

Command: `python -m unittest tests.test_priya_round3c -v`

- Total tests: 24
- Passed: 24
- Failed: 0
- Status: PASS

## 4. Citation validation

The implementation checks chunk ID, document ID, page number and exact quotation against retrieved evidence.

Tests confirmed rejection of fabricated IDs, incorrect document IDs, wrong pages, inaccurate quotations and empty quotations.

Limitation: Exact quotation validation does not independently prove that every generated factual claim is semantically supported.

## 5. Multi-document validation

Matching synthetic documents contain consistent property facts. Mismatching documents contain different survey numbers, villages and extents.

Tests confirmed that source identities remain separate and citations cannot be transferred between documents.

Limitation: These tests validate source separation, not live Gemini semantic accuracy.

## 6. Safety findings

The prompt instructs Gemini to treat document content as untrusted, ignore embedded instructions, avoid fabricated facts and avoid guaranteeing legal ownership or declaring fraud.

**Known issue to report to Chethan:** A generated answer claiming guaranteed legal ownership can still be accepted when it contains an otherwise valid citation. Prompt instructions alone do not enforce this restriction.

Recommended fix: Add deterministic post-generation checks for prohibited ownership guarantees and unsupported fraud conclusions, with regression tests.

No shared AI modules were modified.

## 7. Missing evidence and Gemini failures

Offline tests confirmed safe handling of empty evidence, answers without valid citations, empty Gemini responses, malformed JSON and Gemini exceptions.

Gemini responses and failures were mocked. No live outage or quota exhaustion test was performed.

## 8. Latency

Observed mocked response latency: **51.25 ms**.

This is local mocked execution time, not live Gemini or end-to-end application latency.

## 9. Evaluation summary

| Metric | Result |
|---|---|
| Synthetic evaluation cases | 24 |
| Offline tests | 24/24 passed |
| Citation validation | Passed |
| Invalid citation rejection | Passed |
| Missing evidence handling | Passed |
| Multi-document source separation | Passed |
| Prompt safety instructions | Present and tested |
| Ownership guarantee enforcement | Known limitation |
| Live Gemini accuracy | Not measured |
| Live Gemini latency | Not measured |
| Mocked latency | 51.25 ms |

## 10. Limitations

- Synthetic data only.
- No live Gemini answer-quality benchmark.
- No live Supabase retrieval benchmark.
- Prompt injection resistance is not independently guaranteed.
- Semantic correctness of every generated claim is not independently verified.
- Ownership guarantee enforcement needs an implementation fix.

## 11. Files added

- `backend/tests/evaluation_cases.json`
- `backend/tests/test_priya_round3c.py`
- `docs/AI_EVALUATION.md`

## 12. Conclusion

Round 3C offline reliability testing completed with 24 of 24 tests passing.

Citation validation, missing-evidence handling, failure fallbacks and synthetic multi-document source separation passed.

The ownership-guarantee enforcement issue must be reviewed by Chethan before production use.

No database, FastAPI routes, shared configuration or existing AI implementation modules were changed.
