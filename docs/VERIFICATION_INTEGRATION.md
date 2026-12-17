# STHIRA AI — Verification Integration Contract

**Member:** Pooja
**Branch:** `pooja-verification`
**Module:** Verification, Government-Assisted Checks and Reporting

## 1. Purpose

This document defines the function contracts for the existing verification engines and the Round 3B orchestration pipeline.

The pipeline accepts structured property facts extracted from multiple documents, executes deterministic verification engines, and returns JSON-serializable results.

Government checks are prepared for user-assisted verification. The pipeline does not perform live government retrieval or establish legal ownership.

## 2. Property Matcher

**Function**

`match_property(property_data: dict, document_facts: dict) -> dict`

**Purpose**

Compares property identifiers between the supplied property record and document facts.

**Example input**

```python
property_data = {
    "state": "Andhra Pradesh",
    "district": "Krishna",
    "village": "Yanamalakuduru",
    "survey_number": "123/2"
}

document_facts = {
    "state": "Andhra Pradesh",
    "district": "Krishna",
    "village": "Yanamalakuduru",
    "survey_number": "123/2"
}
```

**Return structure**

- `status`: `verified_match`, `potential_match`, `discrepancy`, or `insufficient_evidence`
- `matched_fields`: identifiers that match
- `conflicting_fields`: identifiers that differ
- `missing_fields`: identifiers unavailable for comparison
- `explanation`: human-readable result

Owner names are not treated as proof of property identity.

## 3. Document Comparison Engine

**Function**

`compare_documents(documents: list[dict]) -> list[dict]`

**Purpose**

Compares facts across supplied documents.

**Example input**

```python
documents = [
    {
        "document_id": "DOC-001",
        "document_type": "sale_deed",
        "facts": {
            "village": "Yanamalakuduru",
            "survey_number": "123/2",
            "extent": 200,
            "extent_unit": "sq yards"
        }
    },
    {
        "document_id": "DOC-002",
        "document_type": "sale_deed",
        "facts": {
            "village": "Yanamalakuduru",
            "survey_number": "123/2",
            "extent": 250,
            "extent_unit": "sq yards"
        }
    }
]
```

**Return structure**

A list of findings containing:

- `category`
- `field`
- `status`
- `severity`
- `title`
- `explanation`
- `document_ids`
- `evidence`
- `recommended_action`

Missing or unsupported measurement units are treated as unknown rather than automatically reported as conflicts.

## 4. Financial / Encumbrance Engine

**Function**

`analyse_encumbrances(documents: list[dict]) -> list[dict]`

**Purpose**

Examines supplied mortgage and release entries and matches them using property identity and mortgage references.

**Example input**

```python
documents = [
    {
        "document_id": "DOC-003",
        "facts": {
            "district": "Krishna",
            "village": "Yanamalakuduru",
            "survey_number": "123/2",
            "mortgage_entries": [
                {
                    "reference": "MORT-100",
                    "evidence": "Mortgage entry supplied"
                }
            ]
        }
    }
]
```

**Return structure**

A list of financial findings containing:

- `category`
- `field`
- `status`
- `severity`
- `title`
- `explanation`
- `document_ids`
- `evidence`
- `recommended_action`

Possible statuses include `release_reference_matched`, `release_evidence_not_found`, `uncertain`, `incomplete`, and `unresolved`.

A missing release reference does not prove that a mortgage remains active. A matched reference is not independent confirmation that a liability has been discharged.

## 5. Government-Assisted Verification

**Functions**

```python
get_applicable_sources(property_type: str) -> list[dict]

prepare_source_check(
    source_id: str,
    property_identifiers: dict
) -> dict
```

**Purpose**

Identifies applicable government sources and prepares checks based on the identifiers supplied.

**Example input**

```python
property_type = "open_plot"

property_identifiers = {
    "district": "Krishna",
    "mandal": "Penamaluru",
    "village": "Yanamalakuduru",
    "survey_number": "123/2"
}
```

**Return structure**

`get_applicable_sources` returns source registry records.

`prepare_source_check` returns a structured result with:

- `status`
- `source_id`
- `access_mode`
- `required_identifiers`
- `missing_identifiers`
- `provided_identifiers`
- `automation_permission`
- `live_retrieval_performed`

The access mode is user-assisted. No government response is fabricated or represented as live retrieval.

## 6. Property Checklist

**Function**

`get_property_checklist(property_type: str) -> dict`

**Purpose**

Returns a checklist appropriate to the property type.

Supported types:

- `agricultural`
- `open_plot`
- `apartment`
- `independent_house`
- `commercial`

**Example input**

```python
checklist = get_property_checklist("open_plot")
```

**Return structure**

- `property_type`
- `total_items`
- `checklist`
- `disclaimer`

Each checklist item includes `item_id`, `title`, `description`, `applicability`, `status`, `evidence`, and `notes`.

Items initially have status `not_searched`. This does not mean that a check has passed.

## 7. Valuation Engine

**Function**

```python
estimate_property_value(
    extent,
    extent_unit,
    guideline_rate_per_sq_yard=None,
    asking_price=None,
    comparable_rates_per_sq_yard=None
) -> dict
```

**Purpose**

Calculates indicative values using supplied extent and rates.

**Example input**

```python
valuation = estimate_property_value(
    extent=200,
    extent_unit="sq yards",
    guideline_rate_per_sq_yard=5000,
    asking_price=1200000,
    comparable_rates_per_sq_yard=[
        5500,
        6000,
        5800
    ]
)
```

**Return structure**

Includes:

- `area`
- `area_unit`
- `area_sq_yards`
- `currency`
- `rate_unit`
- `guideline_value`
- `asking_price`
- `asking_rate_per_sq_yard`
- `comparable_count`
- `estimated_market_value`
- `market_rate_per_sq_yard`
- `limitations`

The optional `guideline_rate_per_sq_yard` is included when supplied.

A market estimate is calculated only when at least three comparable rates are supplied. The engine does not fetch official rates or provide certified valuations.

## 8. PDF Report Generator

**Function**

`generate_investigation_report(report_data: dict) -> bytes`

**Purpose**

Generates an A4 PDF investigation report from supplied report data.

**Example input**

```python
report_data = {
    "report_id": "STHIRA-001",
    "property": {
        "district": "Krishna",
        "village": "Yanamalakuduru",
        "survey_number": "123/2"
    },
    "executive_summary": "Preliminary document review.",
    "findings": [],
    "checklist": {},
    "valuation": {},
    "evidence": [],
    "recommendations": [
        "Complete pending official checks."
    ]
}
```

**Return**

PDF content as Python `bytes`, beginning with the PDF file signature `%PDF-`.

The function returns bytes and does not independently save the PDF to disk.

## 9. Round 3B Verification Orchestration

**Function**

```python
run_verification(
    property_data: dict,
    documents: list[dict],
    investigation_type: str
) -> dict
```

**Purpose**

Coordinates the property matcher, comparison engine, financial engine, checklist engine, valuation engine and government-assisted verification functions.

**Example input**

```python
property_data = {
    "state": "Andhra Pradesh",
    "district": "Krishna",
    "mandal": "Penamaluru",
    "village": "Yanamalakuduru",
    "survey_number": "123/2",
    "subdivision": "A",
    "extent": 200,
    "extent_unit": "sq yards"
}

documents = [
    {
        "document_id": "DOC-001",
        "document_type": "sale_deed",
        "facts": {
            "district": "Krishna",
            "village": "Yanamalakuduru",
            "survey_number": "123/2",
            "subdivision": "A",
            "extent": 200,
            "extent_unit": "sq yards",
            "page_number": 4,
            "quotation": "Survey number 123/2"
        }
    }
]

result = run_verification(
    property_data,
    documents,
    "open_plot"
)
```

**Return structure**

The JSON-serializable result contains:

- `investigation_type`
- `property_matching`
- `conflicting_information`
- `missing_evidence`
- `financial_observations`
- `verification_findings`
- `checklist`
- `valuation`
- `government_verification_requirements`
- `recommended_next_steps`
- `limitations`
- `live_government_retrieval_performed`

Where available, findings preserve document IDs, page numbers, quotations and supporting evidence references. Missing provenance is not invented.

## 10. Safety and Verification Limitations

1. Document matching does not establish legal ownership.
2. Missing information is not proof of fraud or a legal issue.
3. No live government retrieval is performed by the Round 3B pipeline.
4. Government verification must be completed through applicable official channels.
5. Missing mortgage release evidence does not prove an active mortgage.
6. Valuation is indicative and depends on supplied inputs.
7. Findings should be reviewed against original documents and authoritative records by qualified professionals.

---

**Round 3B deliverable:** Reusable verification orchestration, structured findings, evidence provenance, automated tests and integration documentation.
