
"""Automated tests for STHIRA AI Round 3C synthetic demo scenarios."""

import json
import tempfile
import unittest

from backend.demo.round3c_demo import (
    OUTPUT,
    SCENARIOS,
    run_all_demos,
)
from app.verification.verification_pipeline import run_verification


class TestRound3CDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory(
            prefix="sthira_round3c_test_"
        )
        cls.addClassCleanup(cls.temp_dir.cleanup)

        cls.manifest = run_all_demos(
            output_dir=cls.temp_dir.name
        )

    def get_result(self, scenario_id):
        return self.manifest[scenario_id]["actual_pipeline_result"]

    def test_three_scenarios_exist(self):
        self.assertEqual(len(SCENARIOS), 3)
        self.assertEqual(len(self.manifest), 3)

    def test_matching_documents(self):
        result = self.get_result("scenario_1_matching")

        self.assertEqual(
            [item["status"] for item in result["property_matching"]],
            ["verified_match", "verified_match"],
        )
        self.assertEqual(result["verification_findings"], [])

    def test_conflicting_survey_number(self):
        result = self.get_result("scenario_2_conflicting")

        self.assertTrue(any(
            item.get("field") == "survey_number"
            and item.get("status") == "conflict"
            for item in result["verification_findings"]
        ))

        self.assertEqual(
            result["property_matching"][1]["status"],
            "discrepancy",
        )

    def test_conflicting_extent(self):
        result = self.get_result("scenario_2_conflicting")

        self.assertTrue(any(
            item.get("field") == "extent"
            and item.get("status") == "conflict"
            for item in result["verification_findings"]
        ))

    def test_conflicting_owner_name(self):
        result = self.get_result("scenario_2_conflicting")

        self.assertTrue(any(
            item.get("field") == "owner_name"
            and item.get("status") == "different_name"
            for item in result["verification_findings"]
        ))

    def test_conflicting_seller_name(self):
        result = self.get_result("scenario_2_conflicting")

        self.assertTrue(any(
            item.get("field") == "seller_name"
            and item.get("status") == "different_name"
            for item in result["verification_findings"]
        ))

    def test_mortgage_without_release(self):
        result = self.get_result("scenario_3_mortgage")

        observations = result["financial_observations"]

        self.assertTrue(any(
            item.get("status") == "release_evidence_not_found"
            and item.get("field") == "mortgage_release"
            for item in observations
        ))

    def test_mortgage_evidence_provenance(self):
        result = self.get_result("scenario_3_mortgage")

        finding = next(
            item for item in result["financial_observations"]
            if item.get("field") == "mortgage_release"
        )

        self.assertIn("S3-DOC-002", finding["document_ids"])
        self.assertIn("Synthetic mortgage entry", finding["evidence"])

    def test_mortgage_recommended_actions(self):
        result = self.get_result("scenario_3_mortgage")

        self.assertTrue(any(
            "encumbrance certificate" in action.lower()
            for action in result["recommended_next_steps"]
        ))

    def test_no_legal_ownership_guarantee(self):
        for scenario_id in SCENARIOS:
            result = self.get_result(scenario_id)

            self.assertFalse(
                result["live_government_retrieval_performed"]
            )
            self.assertTrue(any(
                "do not establish legal ownership" in item.lower()
                for item in result["limitations"]
            ))

    def test_all_six_pdfs_generated(self):
        all_pdfs = [
            pdf
            for scenario in self.manifest.values()
            for pdf in scenario["pdf_files"]
        ]

        self.assertEqual(len(all_pdfs), 6)

        for relative_path in all_pdfs:
            path = OUTPUT.parent.parent / relative_path
            self.assertTrue(path.is_file(), str(path))
            self.assertGreater(path.stat().st_size, 1000)

            with path.open("rb") as pdf:
                self.assertEqual(pdf.read(8), b"%PDF-1.4")

    def test_pdf_watermark_text_present_in_generation_source(self):
        from pathlib import Path
        import backend.demo.round3c_demo as demo_module

        source = Path(demo_module.__file__).read_text(encoding="utf-8")

        self.assertIn(
            "SYNTHETIC DEMO DATA — NOT A LEGAL RECORD",
            source,
        )
        self.assertIn(
            "SYNTHETIC DEMO DATA — NOT FOR LEGAL USE",
            source,
        )

    def test_manifest_is_json_serializable(self):
        encoded = json.dumps(self.manifest)
        self.assertIsInstance(encoded, str)

    def test_manifest_marks_synthetic_data(self):
        for scenario in self.manifest.values():
            self.assertTrue(scenario["synthetic_demo_only"])
            self.assertTrue(scenario["expected_findings"])
            self.assertTrue(scenario["expected_actions"])
            self.assertTrue(scenario["ai_chat_questions"])

    def test_government_checks_are_user_assisted(self):
        for scenario_id in SCENARIOS:
            result = self.get_result(scenario_id)

            self.assertTrue(
                result["government_verification_requirements"]
            )
            self.assertFalse(
                result["live_government_retrieval_performed"]
            )

    def test_direct_pipeline_execution(self):
        scenario = SCENARIOS["scenario_1_matching"]

        result = run_verification(
            scenario["registration_input"],
            scenario["documents"],
            scenario["investigation_type"],
        )

        self.assertEqual(
            result["property_matching"][0]["status"],
            "verified_match",
        )


if __name__ == "__main__":
    unittest.main()
