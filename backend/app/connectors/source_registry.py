"""Registry of property due-diligence information sources.

URLs and access details are recorded conservatively. Unknown does not
mean that a source is unavailable or that automated access is permitted.
"""

from copy import deepcopy


LAST_CHECKED = "2026-12-16"

SOURCE_REGISTRY = [
    {
        "source_id": "ap_meebhoomi",
        "source_name": "MeeBhoomi - Andhra Pradesh Land Records",
        "official_url": "https://meebhoomi.ap.gov.in/",
        "supported_checks": ["land_records", "adangal", "1b", "land_details"],
        "required_identifiers": ["district", "mandal", "village", "survey_number"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "user_assisted",
        "last_checked": LAST_CHECKED,
        "limitations": "Portal availability and access requirements must be "
                       "checked for each service. No automated access permission verified."
    },
    {
        "source_id": "ap_webland",
        "source_name": "WEBLAND - Andhra Pradesh",
        "official_url": None,
        "supported_checks": ["mutation_records", "land_account_records"],
        "required_identifiers": ["district", "mandal", "village", "survey_number"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "unverified",
        "last_checked": LAST_CHECKED,
        "limitations": "Official endpoint and public access workflow require "
                       "independent verification before integration."
    },
    {
        "source_id": "ap_igrs",
        "source_name": "Andhra Pradesh Registration and Stamps Department",
        "official_url": None,
        "supported_checks": ["registered_document_search", "registration_details"],
        "required_identifiers": ["registration_number", "registration_year", "sro"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "unverified",
        "last_checked": LAST_CHECKED,
        "limitations": "Official search endpoint and access conditions require "
                       "verification. Do not assume public API availability."
    },
    {
        "source_id": "ap_encumbrance_certificate",
        "source_name": "Andhra Pradesh Encumbrance Certificate",
        "official_url": None,
        "supported_checks": ["encumbrance_search", "registered_mortgage_entries",
                             "registered_release_entries"],
        "required_identifiers": ["sro", "village", "survey_number",
                                 "document_number", "date_range"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "user_assisted",
        "last_checked": LAST_CHECKED,
        "limitations": "EC access, fees, historical coverage and release matching "
                       "must be verified with the official registration service."
    },
    {
        "source_id": "ap_section_22a",
        "source_name": "Section 22-A Prohibited Properties - West Godavari",
        "official_url": "https://westgodavari.ap.gov.in/prohibited-properties-u-s-22a-registration/",
        "supported_checks": ["prohibited_property_list_review"],
        "required_identifiers": ["district", "mandal", "village", "survey_number"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "user_assisted",
        "last_checked": LAST_CHECKED,
        "limitations": "Observed district page lists downloadable records by mandal. "
                       "Coverage is district-specific. Reproduction permission is "
                       "required as stated in the website policy. No scraping or indexing."
    },
    {
        "source_id": "ap_rera",
        "source_name": "Andhra Pradesh Real Estate Regulatory Authority",
        "official_url": None,
        "supported_checks": ["project_registration", "project_details",
                             "promoter_details", "project_reports"],
        "required_identifiers": ["project_registration_number", "project_name",
                                 "promoter_name"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "user_assisted",
        "last_checked": LAST_CHECKED,
        "limitations": "Some portal sections report work in progress. Individual "
                       "project lookup and data completeness must be verified."
    },
    {
        "source_id": "ap_apdpms",
        "source_name": "Andhra Pradesh Development Permission Management System",
        "official_url": "https://portal.apdpms.ap.gov.in/",
        "supported_checks": ["building_permission", "layout_approval",
                             "development_permission"],
        "required_identifiers": ["application_number", "local_body",
                                 "property_location"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "user_assisted",
        "last_checked": LAST_CHECKED,
        "limitations": "Portal notice states APDPMS 1.0 is disabled and applications "
                       "must use APDPMS 2.0. Staff login is required for staff access. "
                       "Individual public lookup was not verified."
    },
    {
        "source_id": "ecourts",
        "source_name": "eCourts - Andhra Pradesh District Courts",
        "official_url": "https://ecourts.gov.in/",
        "supported_checks": ["court_case_search", "case_status", "court_orders"],
        "required_identifiers": ["case_number", "party_name", "court_name"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "user_assisted",
        "last_checked": LAST_CHECKED,
        "limitations": "Court case information requires careful identity matching. "
                       "A name match alone does not establish that a case concerns "
                       "the property under review."
    },
    {
        "source_id": "ap_orcms",
        "source_name": "Andhra Pradesh ORCMS",
        "official_url": None,
        "supported_checks": ["source_check_pending"],
        "required_identifiers": [],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "unverified",
        "last_checked": LAST_CHECKED,
        "limitations": "Official portal identity, URL, scope and access workflow "
                       "have not been verified. Do not integrate until confirmed."
    },
    {
        "source_id": "cersai",
        "source_name": "Central Registry of Securitisation Asset Reconstruction "
                       "and Security Interest of India",
        "official_url": None,
        "supported_checks": ["security_interest_search"],
        "required_identifiers": ["asset_details", "borrower_details"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "unverified",
        "last_checked": LAST_CHECKED,
        "limitations": "Official search endpoint, eligibility, fees and access "
                       "conditions require verification. Do not infer a clear "
                       "security-interest status from missing data."
    },
    {
        "source_id": "ap_municipal_tax",
        "source_name": "Andhra Pradesh Commissioner and Director of Municipal Administration",
        "official_url": "https://cdma.ap.gov.in/",
        "supported_checks": ["municipal_property_tax", "property_tax_dues",
                             "assessment_details"],
        "required_identifiers": ["urban_local_body", "assessment_number",
                                 "property_owner_or_address"],
        "login_required": None,
        "captcha_required": None,
        "payment_required": None,
        "automation_permission": None,
        "integration_mode": "user_assisted",
        "last_checked": LAST_CHECKED,
        "limitations": "Services vary by urban local body. Property-tax records "
                       "do not independently establish legal ownership or title."
    },
]


def get_source_registry():
    """Return a copy so callers cannot mutate the shared registry."""
    return deepcopy(SOURCE_REGISTRY)


def get_source(source_id):
    """Return one source by ID, or None if it is not registered."""
    for source in SOURCE_REGISTRY:
        if source["source_id"] == source_id:
            return deepcopy(source)
    return None
