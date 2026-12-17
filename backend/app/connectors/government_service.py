
"""User-assisted government source verification for STHIRA AI."""

from backend.app.connectors.source_registry import get_source


PROPERTY_SOURCE_MAP = {
    "agricultural": [
        "ap_meebhoomi", "ap_webland", "ap_igrs",
        "ap_encumbrance_certificate", "ap_section_22a", "ecourts",
    ],
    "open_plot": [
        "ap_meebhoomi", "ap_igrs", "ap_encumbrance_certificate",
        "ap_section_22a", "ap_apdpms", "ap_rera",
        "ap_municipal_tax", "ecourts",
    ],
    "apartment": [
        "ap_meebhoomi", "ap_igrs", "ap_encumbrance_certificate",
        "ap_rera", "ap_apdpms", "ap_municipal_tax", "ecourts",
    ],
    "independent_house": [
        "ap_meebhoomi", "ap_igrs", "ap_encumbrance_certificate",
        "ap_section_22a", "ap_apdpms", "ap_municipal_tax", "ecourts",
    ],
    "commercial": [
        "ap_meebhoomi", "ap_igrs", "ap_encumbrance_certificate",
        "ap_section_22a", "ap_apdpms", "ap_municipal_tax", "ecourts",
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


def _normalise_property_type(property_type):
    value = str(property_type or "").strip().lower()
    return PROPERTY_TYPE_ALIASES.get(value, value)


def get_applicable_sources(property_type):
    """Return registered sources for a supported property type."""
    property_type = _normalise_property_type(property_type)

    if property_type not in PROPERTY_SOURCE_MAP:
        raise ValueError(f"Unsupported property type: {property_type}")

    sources = []
    for source_id in PROPERTY_SOURCE_MAP[property_type]:
        source = get_source(source_id)
        if source is not None:
            sources.append(dict(source))

    return sources


def prepare_source_check(source_id, property_identifiers):
    """Prepare a manual source check; never accesses an external portal."""
    source = get_source(source_id)

    if source is None:
        return {
            "source_id": source_id,
            "status": "unknown_source",
            "access_mode": "user_assisted",
            "missing_identifiers": [],
            "provided_identifiers": {},
            "live_retrieval_performed": False,
        }

    identifiers = property_identifiers or {}
    required = source.get("required_identifiers") or []

    missing = [
        field for field in required
        if not identifiers.get(field)
    ]

    return {
        "source_id": source_id,
        "source_name": source.get("source_name"),
        "official_url": source.get("official_url"),
        "status": (
            "missing_required_information"
            if missing
            else "ready_for_user_assisted_check"
        ),
        "access_mode": "user_assisted",
        "required_identifiers": required,
        "missing_identifiers": missing,
        "provided_identifiers": {
            field: identifiers[field]
            for field in required
            if identifiers.get(field)
        },
        "automation_permission": source.get("automation_permission"),
        "message": (
            "Provide the missing property identifiers."
            if missing
            else "Open the official source and complete the check manually. "
                 "Record the result and evidence for review."
        ),
        "live_retrieval_performed": False,
    }

