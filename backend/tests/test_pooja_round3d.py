
"""Round 3D final QA tests for STHIRA AI."""

import unittest

from backend.app.verification.normalizer import (
    convert_to_square_yards,
)
from backend.app.verification.valuation_engine import (
    estimate_property_value,
)
from app.verification.verification_pipeline import run_verification


def sample_property(**overrides):
    data = {
        "state": "Andhra Pradesh",
        "district": "Krishna",
        "mandal": "Penamaluru",
        "village": "Yanamalakuduru",
        "survey_number": "123/2",
        "subdivision": "A",
        "extent": 200,
        "extent_unit": "sq yards",
    }
    data.update(overrides)
    return data


def sample_document():
    return {
        "document_id": "R3D-DOC-001",
        "document_type": "sale_deed",
        "facts": {
            "state": "Andhra Pradesh",
            "district": "Krishna",
            "mandal": "Penamaluru",
            "village": "Yanamalakuduru",
            "survey_number": "123/2",
            "subdivision": "A",
            "extent": 200,
            "extent_unit": "sq yards",
        },
    }


class TestRound3DQA(unittest.TestCase):

    def test_incomplete_registration_details(self):
        prop = sample_property(
            village=None,
            survey_number=None,
        )
        result = run_verification(
            prop, [sample_document()], "open_plot"
        )

        self.assertNotEqual(
            result["property_matching"][0]["status"],
            "verified_match",
        )

    def test_no_documents_no_verification_claim(self):
        result = run_verification(
            sample_property(), [], "open_plot"
        )

        self.assertEqual(result["property_matching"], [])
        self.assertTrue(result["missing_evidence"])
        self.assertFalse(result["live_government_retrieval_performed"])

    def test_unsupported_area_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert_to_square_yards(200, "unknown unit")

    def test_missing_area_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert_to_square_yards(200, None)

    def test_invalid_comparable_rate_rejected(self):
        with self.assertRaises(ValueError):
            estimate_property_value(
                200,
                "sq yards",
                comparable_rates_per_sq_yard=[5000, -100, 6000],
            )

    def test_two_comparables_do_not_produce_market_estimate(self):
        result = estimate_property_value(
            200,
            "sq yards",
            comparable_rates_per_sq_yard=[5000, 6000],
        )

        self.assertEqual(result["comparable_count"], 2)
        self.assertIsNone(result["estimated_market_value"])

    def test_three_comparables_produce_indicative_estimate(self):
        result = estimate_property_value(
            200,
            "sq yards",
            comparable_rates_per_sq_yard=[5000, 6000, 5500],
        )

        self.assertEqual(result["comparable_count"], 3)
        self.assertIsNotNone(result["estimated_market_value"])
        self.assertIn(
            "indicative calculation",
            " ".join(result["limitations"]),
        )


if __name__ == "__main__":
    unittest.main()
