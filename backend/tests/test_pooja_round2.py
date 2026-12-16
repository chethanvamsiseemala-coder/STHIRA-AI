"""Synthetic tests for Pooja's STHIRA AI Round 2 modules."""

import unittest

from backend.app.verification.normalizer import convert_to_square_yards
from backend.app.verification.property_matcher import match_property
from backend.app.verification.comparison_engine import compare_documents
from backend.app.verification.financial_engine import analyse_encumbrances
from backend.app.connectors.source_registry import get_source_registry, get_source


class NormalizerTests(unittest.TestCase):

    def test_equivalent_area_units(self):
        self.assertAlmostEqual(
            float(convert_to_square_yards(1, "acre")),
            float(convert_to_square_yards(4840, "sq yd")),
        )

    def test_unsupported_measurement_unit(self):
        with self.assertRaises(ValueError):
            convert_to_square_yards(100, "unknown unit")


class PropertyMatcherTests(unittest.TestCase):

    def test_matching_survey_and_location(self):
        p = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123/1",
        }
        d = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123/1",
        }
        self.assertEqual(match_property(p, d)["status"], "verified_match")

    def test_different_survey_numbers(self):
        p = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123/1",
        }
        d = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123/2",
        }
        result = match_property(p, d)
        self.assertEqual(result["status"], "discrepancy")
        self.assertIn("survey_number", result["conflicting_fields"])

    def test_same_survey_number_different_villages(self):
        p = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123",
        }
        d = {
            "district": "Krishna",
            "village": "Jaggayyapeta",
            "survey_number": "123",
        }
        self.assertEqual(match_property(p, d)["status"], "discrepancy")

    def test_same_owner_name_unrelated_properties(self):
        p = {"owner_name": "Rama Kumar"}
        d = {"owner_name": "Rama Kumar"}
        result = match_property(p, d)
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertEqual(result["matched_fields"], [])

    def test_conflicting_property_identifiers(self):
        p = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123/1",
        }
        d = {
            "district": "Guntur",
            "village": "Nandigama",
            "survey_number": "123/1",
        }
        self.assertEqual(match_property(p, d)["status"], "discrepancy")

    def test_missing_owner_information_does_not_prevent_identifier_match(self):
        p = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123/1",
        }
        d = {
            "district": "Krishna",
            "village": "Nandigama",
            "survey_number": "123/1",
        }
        result = match_property(p, d)
        self.assertEqual(result["status"], "verified_match")


class ComparisonEngineTests(unittest.TestCase):

    def test_different_land_extents(self):
        docs = [
            {"document_id": "D1", "facts": {
                "extent": 1, "extent_unit": "acre"}},
            {"document_id": "D2", "facts": {
                "extent": 2, "extent_unit": "acre"}},
        ]
        findings = compare_documents(docs)
        self.assertTrue(any(f["field"] == "extent" for f in findings))

    def test_equivalent_areas_do_not_create_finding(self):
        docs = [
            {"document_id": "D1", "facts": {
                "extent": 1, "extent_unit": "acre"}},
            {"document_id": "D2", "facts": {
                "extent": 4840, "extent_unit": "sq yd"}},
        ]
        findings = compare_documents(docs)
        self.assertFalse(any(f["field"] == "extent" for f in findings))

    def test_missing_extent_is_not_reported_as_conflict(self):
        docs = [
            {"document_id": "D1", "facts": {
                "extent": 1, "extent_unit": "acre"}},
            {"document_id": "D2", "facts": {}},
        ]
        self.assertEqual(compare_documents(docs), [])

    def test_unsupported_extent_unit_is_unknown(self):
        docs = [
            {"document_id": "D1", "facts": {
                "extent": 1, "extent_unit": "unknown"}},
            {"document_id": "D2", "facts": {
                "extent": 1, "extent_unit": "acre"}},
        ]
        findings = compare_documents(docs)
        self.assertTrue(any(
            f["field"] == "extent" and f["status"] == "unknown"
            for f in findings
        ))


class FinancialEngineTests(unittest.TestCase):

    def test_mortgage_without_release_evidence(self):
        docs = [{
            "document_id": "D1",
            "facts": {
                "district": "Krishna",
                "village": "Nandigama",
                "survey_number": "123/1",
                "mortgage_entries": [{"reference": "MORT/45/2024"}],
            },
        }]
        findings = analyse_encumbrances(docs)
        self.assertTrue(any(
            f["status"] == "release_evidence_not_found"
            for f in findings
        ))

    def test_mortgage_with_matching_release(self):
        docs = [
            {
                "document_id": "D1",
                "facts": {
                    "district": "Krishna",
                    "village": "Nandigama",
                    "survey_number": "123/1",
                    "mortgage_entries": [{"reference": "MORT/45/2024"}],
                },
            },
            {
                "document_id": "D2",
                "facts": {
                    "district": "Krishna",
                    "village": "Nandigama",
                    "survey_number": "123/1",
                    "release_entries": [{"reference": "MORT/45/2024"}],
                },
            },
        ]
        findings = analyse_encumbrances(docs)
        self.assertTrue(any(
            f["status"] == "release_reference_matched"
            for f in findings
        ))


class SourceRegistryTests(unittest.TestCase):

    def test_registry_has_required_fields(self):
        required = {
            "source_id", "source_name", "official_url",
            "supported_checks", "required_identifiers",
            "login_required", "captcha_required", "payment_required",
            "automation_permission", "integration_mode",
            "last_checked", "limitations",
        }
        for source in get_source_registry():
            self.assertTrue(required.issubset(source.keys()))

    def test_unknown_source_returns_none(self):
        self.assertIsNone(get_source("not_a_real_source"))


if __name__ == "__main__":
    unittest.main()
