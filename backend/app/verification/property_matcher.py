"""Compare property identifiers between a property record and document facts."""

from backend.app.verification.normalizer import (
    normalize_location,
    normalize_registration_number,
    normalize_survey_number,
)


def _value(data, field):
    """Return a non-empty value, treating blank strings as missing."""
    value = data.get(field)
    if value is None:
        return None
    if isinstance(value, str) and not value.strip():
        return None
    return value


def _normalize(field, value):
    """Apply the appropriate comparison normalizer."""
    if field in {"state", "district", "mandal", "village"}:
        return normalize_location(value)
    if field in {"survey_number", "subdivision"}:
        return normalize_survey_number(value)
    if field == "registration_number":
        return normalize_registration_number(value)
    if field == "registration_year":
        return str(value).strip()
    return str(value).strip().casefold()


def match_property(property_data: dict, document_facts: dict) -> dict:
    """
    Compare property identifiers with facts extracted from a document.

    Owner names are deliberately excluded: a matching owner name alone
    cannot establish that two records refer to the same property.
    """
    fields = (
        "state",
        "district",
        "mandal",
        "village",
        "survey_number",
        "subdivision",
        "registration_number",
        "registration_year",
    )

    matched_fields = []
    conflicting_fields = []
    missing_fields = []

    for field in fields:
        property_value = _value(property_data, field)
        document_value = _value(document_facts, field)

        if property_value is None or document_value is None:
            missing_fields.append(field)
            continue

        if _normalize(field, property_value) == _normalize(field, document_value):
            matched_fields.append(field)
        else:
            conflicting_fields.append(field)

    # A conflicting survey number or location prevents an automatic match.
    if conflicting_fields:
        status = "discrepancy"
        explanation = (
            "One or more property identifiers conflict. The records must "
            "not be treated as the same property without further review."
        )
    elif (
        "survey_number" in matched_fields
        and "district" in matched_fields
        and "village" in matched_fields
    ):
        status = "verified_match"
        explanation = (
            "The survey number, district, and village match. This is an "
            "identifier match only, not verification of legal ownership."
        )
    elif matched_fields:
        status = "potential_match"
        explanation = (
            "Some available identifiers match, but the location and "
            "property identifiers are not complete enough for a verified match."
        )
    else:
        status = "insufficient_evidence"
        explanation = (
            "There is insufficient matching property-identification evidence. "
            "Missing information must not be treated as a match."
        )

    return {
        "status": status,
        "matched_fields": matched_fields,
        "conflicting_fields": conflicting_fields,
        "missing_fields": missing_fields,
        "explanation": explanation,
    }
