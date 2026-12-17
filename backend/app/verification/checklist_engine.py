
"""Property due-diligence checklists for STHIRA AI."""

PROPERTY_CHECKLISTS = {
    "agricultural": [
        ("adangal", "Adangal / Pahani record", "Verify cultivation and land details.", "required"),
        ("one_b", "1-B record", "Compare recorded ownership and land details.", "required"),
        ("survey", "Survey and subdivision", "Match survey number, subdivision and extent.", "required"),
        ("mutation", "Mutation history", "Review available mutation entries.", "required"),
        ("classification", "Land classification", "Check land classification and permitted use.", "required"),
        ("restrictions", "Land restrictions", "Check Section 22-A and other applicable restrictions.", "required"),
        ("encumbrance", "Encumbrance certificate", "Review available registered transactions.", "required"),
    ],
    "open_plot": [
        ("title", "Parent land title", "Review title documents and ownership chain.", "required"),
        ("layout", "Approved layout", "Verify layout approval with the competent authority.", "required"),
        ("conversion", "Land conversion", "Check conversion from agricultural use where applicable.", "conditional"),
        ("survey", "Survey and boundaries", "Match plot, survey number, subdivision and boundaries.", "required"),
        ("restrictions", "Land restrictions", "Check prohibited-list and applicable restrictions.", "required"),
        ("encumbrance", "Encumbrance certificate", "Review available registered transactions.", "required"),
    ],
    "apartment": [
        ("rera", "AP RERA registration", "Verify project registration and available disclosures.", "conditional"),
        ("building_approval", "Building permission", "Check approval from the competent authority.", "required"),
        ("occupancy", "Occupancy certificate", "Check occupancy approval where applicable.", "conditional"),
        ("uds", "Undivided share (UDS)", "Compare sale deed UDS with parent land documents.", "required"),
        ("parent_land", "Parent land title", "Review ownership and title history of parent land.", "required"),
        ("tax", "Municipal property tax", "Review tax assessment and outstanding dues.", "required"),
        ("encumbrance", "Encumbrance certificate", "Review available registered transactions.", "required"),
    ],
    "independent_house": [
        ("land_records", "Land records and title", "Verify land ownership and survey details.", "required"),
        ("building_permission", "Building permission", "Check approved building permission.", "required"),
        ("tax", "Municipal property tax", "Review assessment and outstanding dues.", "required"),
        ("approved_plan", "Approved building plan", "Compare available approved plans with the property.", "required"),
        ("encumbrance", "Encumbrance certificate", "Review available registered transactions.", "required"),
        ("restrictions", "Land restrictions", "Check applicable prohibited-list restrictions.", "required"),
    ],
    "commercial": [
        ("land_use", "Land use and zoning", "Check whether the proposed use is permitted.", "required"),
        ("fire", "Fire safety approval", "Check fire approval where applicable to the building and use.", "conditional"),
        ("building", "Building permission", "Verify competent-authority building permissions.", "required"),
        ("tax", "Municipal property tax", "Review tax assessment and outstanding dues.", "required"),
        ("encumbrance", "Encumbrance certificate", "Review available registered transactions.", "required"),
        ("title", "Ownership and title", "Review ownership documents and title history.", "required"),
    ],
}


PROPERTY_TYPE_ALIASES = {
    "agriculture": "agricultural",
    "agricultural_land": "agricultural",
    "plot": "open_plot",
    "open plot": "open_plot",
    "flat": "apartment",
    "house": "independent_house",
    "independent house": "independent_house",
}


def get_property_checklist(property_type):
    """Return a checklist with unverified items marked not_searched."""
    normalised = str(property_type or "").strip().lower()
    normalised = PROPERTY_TYPE_ALIASES.get(normalised, normalised)

    if normalised not in PROPERTY_CHECKLISTS:
        raise ValueError(
            f"Unsupported property type: {normalised}. "
            f"Supported types: {', '.join(PROPERTY_CHECKLISTS)}"
        )

    items = []

    for item_id, title, description, applicability in PROPERTY_CHECKLISTS[normalised]:
        items.append({
            "item_id": item_id,
            "title": title,
            "description": description,
            "applicability": applicability,
            "status": "not_searched",
            "evidence": [],
            "notes": None,
        })

    return {
        "property_type": normalised,
        "total_items": len(items),
        "checklist": items,
        "disclaimer": (
            "Checklist guidance only. Items marked not_searched have not "
            "been verified. Conditional items depend on property-specific "
            "facts and applicable law."
        ),
    }
