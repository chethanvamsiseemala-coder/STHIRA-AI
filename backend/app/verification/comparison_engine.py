"""Compare extracted facts across property documents."""

from itertools import combinations

from backend.app.verification.normalizer import (
    convert_to_square_yards,
    normalize_location,
    normalize_name,
    normalize_registration_number,
    normalize_survey_number,
)


def _present(value):
    return value is not None and not (
        isinstance(value, str) and not value.strip()
    )


def _finding(category, field, status, severity, title, explanation,
             documents, evidence, action):
    return {
        "category": category,
        "field": field,
        "status": status,
        "severity": severity,
        "title": title,
        "explanation": explanation,
        "document_ids": [doc.get("document_id") for doc in documents],
        "evidence": evidence,
        "recommended_action": action,
    }


def _add(findings, documents, category, field, status, severity,
         title, explanation, action):
    evidence = []
    for doc in documents:
        facts = doc.get("facts") or {}
        item = facts.get("evidence")
        if item:
            evidence.append({
                "document_id": doc.get("document_id"),
                "details": item,
            })

    findings.append(_finding(
        category, field, status, severity, title, explanation,
        documents, evidence, action
    ))


def _compare_text(findings, docs, field, normalizer, category="property"):
    values = [(doc, (doc.get("facts") or {}).get(field)) for doc in docs]
    present = [(doc, value) for doc, value in values if _present(value)]

    if len(present) < 2:
        return

    normalized = [normalizer(value) for _, value in present]
    if all(value == normalized[0] for value in normalized):
        return

    _add(
        findings, [doc for doc, _ in present], category, field,
        "conflict", "moderate",
        f"Different {field.replace('_', ' ')} values",
        f"The documents contain different values for {field}. "
        "This difference requires document and property-context review.",
        "Check the original documents and confirm whether the records "
        "refer to the same property and transaction."
    )


def compare_documents(documents: list[dict]) -> list[dict]:
    """
    Compare facts in multiple documents.

    This function reports differences for human review. It does not
    determine fraud, legal ownership, or whether a transfer is legitimate.
    """
    findings = []

    for doc_a, doc_b in combinations(documents, 2):
        facts_a = doc_a.get("facts") or {}
        facts_b = doc_b.get("facts") or {}
        pair = [doc_a, doc_b]

        # Property location and identity.
        for field in ("state", "district", "mandal", "village"):
            a, b = facts_a.get(field), facts_b.get(field)
            if _present(a) and _present(b):
                if normalize_location(a) != normalize_location(b):
                    _add(
                        findings, pair, "property_identity", field,
                        "conflict", "high",
                        f"Different {field.replace('_', ' ')}",
                        f"The documents identify different {field} values.",
                        "Verify the property location using official records."
                    )

        # Survey number and subdivision are checked independently.
        for field in ("survey_number", "subdivision"):
            a, b = facts_a.get(field), facts_b.get(field)
            if _present(a) and _present(b):
                if normalize_survey_number(a) != normalize_survey_number(b):
                    _add(
                        findings, pair, "property_identity", field,
                        "conflict", "high",
                        f"Different {field.replace('_', ' ')}",
                        f"The documents contain conflicting {field} identifiers.",
                        "Check the original survey records and confirm whether "
                        "the documents concern the same land parcel."
                    )

        # Compare registration references only for the same document type.
        if facts_a.get("registration_number") and facts_b.get("registration_number"):
            if doc_a.get("document_type") == doc_b.get("document_type"):
                if normalize_registration_number(
                    facts_a["registration_number"]
                ) != normalize_registration_number(
                    facts_b["registration_number"]
                ):
                    _add(
                        findings, pair, "registration", "registration_number",
                        "different_reference", "low",
                        "Different registration references",
                        "The documents have different registration references. "
                        "Different document numbers alone do not establish "
                        "fraud or a property conflict.",
                        "Confirm the references against the relevant registration records."
                    )

        # Compare extent only when both values and units are available.
        extent_a, unit_a = facts_a.get("extent"), facts_a.get("extent_unit")
        extent_b, unit_b = facts_b.get("extent"), facts_b.get("extent_unit")

        if _present(extent_a) and _present(extent_b):
            if not _present(unit_a) or not _present(unit_b):
                _add(
                    findings, pair, "extent", "extent",
                    "unknown", "unknown",
                    "Extent unit missing",
                    "An extent value is present but its measurement unit is missing.",
                    "Obtain the unit from the original document before comparing areas."
                )
            else:
                try:
                    area_a = convert_to_square_yards(extent_a, unit_a)
                    area_b = convert_to_square_yards(extent_b, unit_b)
                    if abs(area_a - area_b) > 0.01:
                        _add(
                            findings, pair, "extent", "extent",
                            "conflict", "moderate",
                            "Different land extents",
                            "The converted land extents differ by more than "
                            "0.01 square yards. This may reflect a changed "
                            "transaction extent or a document discrepancy.",
                            "Review the original extent descriptions and "
                            "confirm whether the documents cover the same parcel."
                        )
                except (ValueError, ArithmeticError):
                    _add(
                        findings, pair, "extent", "extent",
                        "unknown", "unknown",
                        "Extent could not be compared",
                        "One or both extent values use an invalid or unsupported "
                        "measurement value or unit.",
                        "Confirm the measurement and unit from the original documents."
                    )

        # Boundaries are compared direction by direction.
        for direction in ("north", "south", "east", "west"):
            a = (facts_a.get("boundaries") or {}).get(direction)
            b = (facts_b.get("boundaries") or {}).get(direction)
            if _present(a) and _present(b):
                if normalize_location(a) != normalize_location(b):
                    _add(
                        findings, pair, "boundary", f"boundary_{direction}",
                        "conflict", "moderate",
                        f"Different {direction} boundary descriptions",
                        f"The {direction} boundary descriptions differ. "
                        "Descriptions may change or be worded differently "
                        "between documents.",
                        "Review the original schedules and any supporting survey map."
                    )

        # Compare like-for-like party roles only when document dates match.
        same_date = (
            _present(facts_a.get("document_date"))
            and facts_a.get("document_date") == facts_b.get("document_date")
        )
        if same_date:
            for field in ("owner_name", "seller_name", "buyer_name"):
                a, b = facts_a.get(field), facts_b.get(field)
                if _present(a) and _present(b):
                    if normalize_name(a) != normalize_name(b):
                        _add(
                            findings, pair, "party_details", field,
                            "different_name", "low",
                            f"Different {field.replace('_', ' ')}",
                            f"The same party role has different name text in "
                            "documents dated the same day. Spelling, initials, "
                            "or formatting may explain the difference.",
                            "Review the original names and supporting identity "
                            "documents; do not treat this difference alone as fraud."
                        )

    return findings
