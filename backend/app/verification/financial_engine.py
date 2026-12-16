"""Identify encumbrance and mortgage evidence requiring review."""

from backend.app.verification.normalizer import (
    normalize_location,
    normalize_registration_number,
    normalize_survey_number,
)


def _present(value):
    return value is not None and not (
        isinstance(value, str) and not value.strip()
    )


def _refs(entries):
    result = set()
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        for key in ("reference", "registration_number", "document_number"):
            value = entry.get(key)
            if _present(value):
                result.add(normalize_registration_number(value))
    return result


def _property_identity(doc):
    facts = doc.get("facts") or {}
    return (
        normalize_location(facts.get("district")),
        normalize_location(facts.get("village")),
        normalize_survey_number(facts.get("survey_number")),
        normalize_survey_number(facts.get("subdivision")),
    )


def _identity_complete(identity):
    # District, village and survey number are required for safe matching.
    return all(identity[index] for index in (0, 1, 2))


def analyse_encumbrances(documents: list[dict]) -> list[dict]:
    """
    Analyse supplied mortgage and release entries.

    Missing release evidence does not prove a mortgage is active.
    Missing mortgage evidence does not prove a property is mortgage-free.
    """
    findings = []
    mortgage_records = []
    release_records = []

    for doc in documents:
        facts = doc.get("facts") or {}

        for entry in facts.get("mortgage_entries") or []:
            if isinstance(entry, dict):
                mortgage_records.append((doc, entry))

        for entry in facts.get("release_entries") or []:
            if isinstance(entry, dict):
                release_records.append((doc, entry))

    for doc, mortgage in mortgage_records:
        identity = _property_identity(doc)

        if not _identity_complete(identity):
            findings.append({
                "category": "property_identity",
                "field": "property_identity",
                "status": "uncertain",
                "severity": "unknown",
                "title": "Mortgage property identity is incomplete",
                "explanation": "District, village and survey number are all "
                               "needed for reliable property matching. The "
                               "supplied mortgage record lacks one or more "
                               "of these identifiers.",
                "document_ids": [doc.get("document_id")],
                "evidence": mortgage.get("evidence", mortgage),
                "recommended_action": "Obtain the complete property schedule "
                                      "and verify district, village and survey "
                                      "number before matching any release."
            })
            continue

        mortgage_refs = _refs([mortgage])
        matched_release = None

        for release_doc, release in release_records:
            release_identity = _property_identity(release_doc)

            if not _identity_complete(release_identity):
                continue

            if release_identity != identity:
                continue

            release_refs = _refs([release])
            if mortgage_refs and release_refs and mortgage_refs.intersection(release_refs):
                matched_release = (release_doc, release)
                break

        if matched_release:
            release_doc, release = matched_release
            findings.append({
                "category": "encumbrance",
                "field": "mortgage_release",
                "status": "release_reference_matched",
                "severity": "info",
                "title": "Matching mortgage release reference found",
                "explanation": "A supplied release entry refers to the same "
                               "complete property identifiers and contains a "
                               "matching mortgage reference. This is not "
                               "independent confirmation that the liability "
                               "is fully discharged.",
                "document_ids": [
                    doc.get("document_id"),
                    release_doc.get("document_id"),
                ],
                "evidence": [
                    mortgage.get("evidence", mortgage),
                    release.get("evidence", release),
                ],
                "recommended_action": "Verify the release document and current "
                                      "encumbrance record with the registration authority."
            })
        else:
            findings.append({
                "category": "encumbrance",
                "field": "mortgage_release",
                "status": "release_evidence_not_found",
                "severity": "high",
                "title": "Mortgage entry has no matching release evidence",
                "explanation": "A mortgage entry was supplied, but no release "
                               "entry with a matching reference and complete "
                               "property identity was found. This does not by "
                               "itself establish that the mortgage remains active.",
                "document_ids": [doc.get("document_id")],
                "evidence": mortgage.get("evidence", mortgage),
                "recommended_action": "Obtain an up-to-date encumbrance "
                                      "certificate and verify the mortgage "
                                      "and any release with the registration authority."
            })

    for doc, release in release_records:
        if not _refs([release]):
            findings.append({
                "category": "encumbrance",
                "field": "release_reference",
                "status": "incomplete",
                "severity": "unknown",
                "title": "Release entry lacks a reference identifier",
                "explanation": "The supplied release entry does not contain "
                               "a usable registration or mortgage reference.",
                "document_ids": [doc.get("document_id")],
                "evidence": release.get("evidence", release),
                "recommended_action": "Check the original release document "
                                      "for the mortgage registration reference."
            })

    for doc in documents:
        facts = doc.get("facts") or {}
        for liability in facts.get("unresolved_liabilities") or []:
            findings.append({
                "category": "encumbrance",
                "field": "unresolved_liability",
                "status": "unresolved",
                "severity": "unknown",
                "title": "Unresolved liability noted in supplied data",
                "explanation": str(liability),
                "document_ids": [doc.get("document_id")],
                "evidence": facts.get("evidence"),
                "recommended_action": "Obtain supporting records and have the "
                                      "liability reviewed by a qualified professional."
            })

    return findings
