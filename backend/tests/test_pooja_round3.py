
import unittest

from backend.app.connectors.government_service import (
    get_applicable_sources,
    prepare_source_check,
)
from backend.app.verification.checklist_engine import (
    get_property_checklist,
)
from backend.app.verification.valuation_engine import (
    estimate_property_value,
)
from backend.app.reports.report_generator import (
    generate_investigation_report,
)


class TestPoojaRound3(unittest.TestCase):

    # Government source tests

    def test_meebhoomi_source_available(self):
        sources = get_applicable_sources("agricultural")
        ids = [source["source_id"] for source in sources]
        self.assertIn("ap_meebhoomi", ids)

    def test_apartment_sources_available(self):
        sources = get_applicable_sources("apartment")
        self.assertGreater(len(sources), 0)

    def test_invalid_property_type(self):
        with self.assertRaises(ValueError):
            get_applicable_sources("unknown_type")

    def test_missing_meebhoomi_identifiers(self):
        result = prepare_source_check("ap_meebhoomi", {})
        self.assertEqual(
            result["status"], "missing_required_information"
        )
        self.assertTrue(result["missing_identifiers"])

    def test_source_check_is_user_assisted(self):
        result = prepare_source_check("ap_meebhoomi", {})
        self.assertEqual(result["access_mode"], "user_assisted")

    def test_no_live_retrieval_claimed(self):
        result = prepare_source_check("ap_meebhoomi", {})
        self.assertFalse(result["live_retrieval_performed"])

    def test_unknown_source(self):
        result = prepare_source_check("unknown_source", {})
        self.assertEqual(result["status"], "unknown_source")

    def test_automation_permission_not_assumed(self):
        result = prepare_source_check("ap_meebhoomi", {})
        self.assertIsNone(result["automation_permission"])

    # Property checklist tests

    def test_agricultural_checklist(self):
        result = get_property_checklist("agricultural")
        self.assertGreater(result["total_items"], 0)

    def test_open_plot_checklist(self):
        result = get_property_checklist("open_plot")
        self.assertGreater(result["total_items"], 0)

    def test_apartment_checklist(self):
        result = get_property_checklist("apartment")
        self.assertGreater(result["total_items"], 0)

    def test_independent_house_checklist(self):
        result = get_property_checklist("independent_house")
        self.assertGreater(result["total_items"], 0)

    def test_commercial_checklist(self):
        result = get_property_checklist("commercial")
        self.assertGreater(result["total_items"], 0)

    def test_checklist_items_start_not_searched(self):
        for property_type in (
            "agricultural",
            "open_plot",
            "apartment",
            "independent_house",
            "commercial",
        ):
            result = get_property_checklist(property_type)
            for item in result["checklist"]:
                self.assertEqual(item["status"], "not_searched")

    def test_invalid_checklist_type(self):
        with self.assertRaises(ValueError):
            get_property_checklist("invalid_type")

    # Valuation tests

    def test_guideline_value_calculation(self):
        result = estimate_property_value(
            200, "sq yards", 5000
        )
        self.assertEqual(result["guideline_value"], 1000000.0)

    def test_comparable_market_estimate(self):
        result = estimate_property_value(
            200,
            "sq yards",
            comparable_rates_per_sq_yard=[5500, 6000, 5800],
        )
        self.assertEqual(result["comparable_count"], 3)
        self.assertIsNotNone(result["estimated_market_value"])

    def test_insufficient_comparables(self):
        result = estimate_property_value(
            200,
            "sq yards",
            comparable_rates_per_sq_yard=[5500, 6000],
        )
        self.assertIsNone(result["estimated_market_value"])

    def test_invalid_extent(self):
        with self.assertRaises(ValueError):
            estimate_property_value(0, "sq yards")

    def test_negative_rate(self):
        with self.assertRaises(ValueError):
            estimate_property_value(
                200, "sq yards", -5000
            )

    # PDF report tests

    def test_pdf_returns_bytes(self):
        pdf = generate_investigation_report({})
        self.assertIsInstance(pdf, bytes)

    def test_pdf_has_valid_header(self):
        pdf = generate_investigation_report({})
        self.assertTrue(pdf.startswith(b"%PDF-"))

    def test_pdf_contains_report_content(self):
        pdf = generate_investigation_report({
            "property_details": {
                "property_type": "Open Plot",
                "district": "Krishna",
            },
            "executive_summary": "Sample test report",
        })
        self.assertGreater(len(pdf), 1000)


if __name__ == "__main__":
    unittest.main()
