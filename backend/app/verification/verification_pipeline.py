
"""Orchestrate STHIRA AI's deterministic property verification engines."""

from decimal import Decimal

from app.connectors.government_service import (
    get_applicable_sources,
    prepare_source_check,
)
from app.verification.checklist_engine import get_property_checklist
from app.verification.comparison_engine import compare_documents
from app.verification.financial_engine import analyse_encumbrances
from app.verification.property_matcher import match_property
from app.verification.valuation_engine import estimate_property_value


def _json_safe(value):
    """Convert Decimal values and nested structures to JSON-safe values."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _source_reference(document):
    """Extract provenance only when it is actually supplied."""
    facts = document.get("facts") or {}
    reference = {"document_id": document.get("document_id")}

    page = facts.get("page_number", facts.get("page"))
    quotation = facts.get("quotation", facts.get("quote"))

    if page is not None:
        reference["page_number"] = page
    if quotation:
        reference["quotation"] = quotation

    evidence = facts.get("evidence")
    if evidence:
        reference["supporting_evidence"] = evidence

    return reference


def _attach_provenance(findings, documents):
    """Attach available document provenance without inventing citations."""
    references = {
        doc.get("document_id"): _source_reference(doc)
        for doc in documents
        if doc.get("document_id") is not None
    }

    enriched = []
    for finding in findings:
        item = dict(finding)
        document_ids = item.get("document_ids") or []
        item["source_references"] = [
            references[doc_id]
            for doc_id in document_ids
            if doc_id in references
        ]
        enriched.append(item)

    return enriched


def run_verification(
    property_data: dict,
    documents: list[dict],
    investigation_type: str,
) -> dict:
    """
    Run available verification engines against supplied document facts.

    No government retrieval is performed. Government checks are prepared
    for user-assisted verification only.
    """
    if not isinstance(property_data, dict):
        raise TypeError("property_data must be a dictionary.")
    if not isinstance(documents, list):
        raise TypeError("documents must be a list.")
    if not all(isinstance(doc, dict) for doc in documents):
        raise TypeError("Every document must be a dictionary.")
    if not isinstance(investigation_type, str) or not investigation_type.strip():
        raise ValueError("investigation_type is required.")

    property_type = investigation_type.strip().casefold()
    matching_results = []

    for document in documents:
        facts = document.get("facts") or {}
        result = match_property(property_data, facts)
        matching_results.append({
            "document_id": document.get("document_id"),
            "document_type": document.get("document_type"),
            **result,
            "source_references": [_source_reference(document)],
        })

    comparison_findings = compare_documents(documents)
    financial_findings = analyse_encumbrances(documents)

    all_findings = _attach_provenance(
        comparison_findings + financial_findings,
        documents,
    )

    conflicts = []

    for result in matching_results:
        if result["conflicting_fields"]:
            conflicts.append({
                "document_id": result["document_id"],
                "conflicting_fields": result["conflicting_fields"],
                "status": result["status"],
                "explanation": result["explanation"],
            })

    for finding in all_findings:
        if finding.get("status") in {
            "conflict",
            "different_reference",
            "different_name",
        }:
            conflicts.append(finding)

    missing_evidence = []

    if not documents:
        missing_evidence.append({
            "field": "documents",
            "reason": "No document facts were supplied.",
            "recommended_action": "Upload relevant property documents.",
        })

    for result in matching_results:
        for field in result["missing_fields"]:
            missing_evidence.append({
                "document_id": result["document_id"],
                "field": field,
                "reason": "The property identifier is missing from one side of the comparison.",
            })

    ownership_fields = ("owner_name", "seller_name", "buyer_name")
    supplied_ownership = any(
        (doc.get("facts") or {}).get(field)
        for doc in documents
        for field in ownership_fields
    )

    if not supplied_ownership:
        missing_evidence.append({
            "field": "ownership_details",
            "reason": "No owner, seller or buyer name was supplied in document facts.",
            "recommended_action": "Review the original registered documents and supporting records.",
        })

    extent_available = any(
        (doc.get("facts") or {}).get("extent") is not None
        for doc in documents
    )
    extent_unit_available = any(
        (doc.get("facts") or {}).get("extent_unit")
        for doc in documents
    )

    if extent_available and not extent_unit_available:
        missing_evidence.append({
            "field": "extent_unit",
            "reason": "An extent is present but no measurement unit was supplied.",
            "recommended_action": "Confirm the area unit from the original document.",
        })

    if not any(
        (doc.get("facts") or {}).get("mortgage_entries")
        or (doc.get("facts") or {}).get("release_entries")
        for doc in documents
    ):
        missing_evidence.append({
            "field": "encumbrance_evidence",
            "reason": "No mortgage or release entries were supplied.",
            "recommended_action": "Obtain and review an up-to-date encumbrance certificate.",
        })

    try:
        checklist = get_property_checklist(property_type)
    except ValueError as exc:
        checklist = {
            "status": "unsupported_property_type",
            "message": str(exc),
            "checklist": [],
        }

    government_requirements = []
    identifiers = {
        key: property_data.get(key)
        for key in (
            "state",
            "district",
            "mandal",
            "village",
            "survey_number",
            "subdivision",
            "registration_number",
            "registration_year",
        )
        if property_data.get(key) is not None
    }

    try:
        applicable_sources = get_applicable_sources(property_type)
        for source in applicable_sources:
            check = prepare_source_check(
                source["source_id"],
                identifiers,
            )
            government_requirements.append(check)
    except ValueError as exc:
        government_requirements.append({
            "status": "unsupported_property_type",
            "message": str(exc),
            "live_retrieval_performed": False,
        })

    valuation = {
        "status": "not_calculated",
        "reason": "Required extent and unit or valuation inputs were not supplied.",
    }

    extent = property_data.get("extent")
    extent_unit = property_data.get("extent_unit")

    if extent is not None and extent_unit:
        try:
            valuation_result = estimate_property_value(
                extent=extent,
                extent_unit=extent_unit,
                guideline_rate_per_sq_yard=property_data.get(
                    "guideline_rate_per_sq_yard"
                ),
                asking_price=property_data.get("asking_price"),
                comparable_rates_per_sq_yard=property_data.get(
                    "comparable_rates_per_sq_yard"
                ),
            )
            valuation = {
                "status": "calculated",
                "result": valuation_result,
            }
        except (ValueError, TypeError) as exc:
            valuation = {
                "status": "not_calculated",
                "reason": str(exc),
            }

    next_steps = []

    if conflicts:
        next_steps.append(
            "Review conflicting identifiers and document differences against the original records."
        )

    if missing_evidence:
        next_steps.append(
            "Collect the missing property identifiers, ownership details and supporting documents."
        )

    if government_requirements:
        next_steps.append(
            "Complete the listed government checks through the applicable official channels."
        )

    if any(
        item.get("status") == "release_evidence_not_found"
        for item in financial_findings
    ):
        next_steps.append(
            "Obtain an up-to-date encumbrance certificate and verify mortgage and release references."
        )

    next_steps.append(
        "Have legal ownership, title continuity and unresolved legal issues reviewed by a qualified professional."
    )

    limitations = [
        "No live government retrieval was performed by this pipeline.",
        "Government checks are prepared for user-assisted verification.",
        "Document extraction and identifier matching do not establish legal ownership.",
        "Missing evidence is not proof that a legal or financial issue exists.",
        "A missing mortgage release entry does not establish that a mortgage remains active.",
        "Valuation is indicative and depends only on supplied inputs; it is not a certified valuation.",
        "Findings require review against original documents and authoritative records.",
    ]

    if not documents:
        limitations.append(
            "No document comparison or document-based financial analysis was possible."
        )

    return _json_safe({
        "investigation_type": property_type,
        "property_matching": matching_results,
        "conflicting_information": conflicts,
        "missing_evidence": missing_evidence,
        "financial_observations": financial_findings,
        "verification_findings": all_findings,
        "checklist": checklist,
        "valuation": valuation,
        "government_verification_requirements": government_requirements,
        "recommended_next_steps": next_steps,
        "limitations": limitations,
        "live_government_retrieval_performed": False,
    })
