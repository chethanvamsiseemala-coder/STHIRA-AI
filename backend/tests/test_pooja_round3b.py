
"""Round 3B tests for STHIRA AI verification orchestration."""

import json
import unittest

from app.verification.verification_pipeline import run_verification


def property_data(**overrides):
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


def document(document_id, **facts):
    return {
        "document_id": document_id,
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
            **facts,
        },
    }


class TestRound3BPipeline(unittest.TestCase):

    def run_case(self, documents, prop=None, investigation_type="open_plot"):
        return run_verification(
            prop or property_data(),
            documents,
            investigation_type,
        )

    def test_matching_documents(self):
        result = self.run_case([
            document("DOC-001"),
            document("DOC-002"),
        ])
        self.assertEqual(
            result["property_matching"][0]["status"],
            "verified_match",
        )
        self.assertEqual(result["conflicting_information"], [])

    def test_mismatching_survey_numbers(self):
        result = self.run_case([
            document("DOC-001"),
            document("DOC-002", survey_number="456/1"),
        ])
        self.assertEqual(
            result["property_matching"][1]["status"],
            "discrepancy",
        )
        self.assertIn(
            "survey_number",
            result["property_matching"][1]["conflicting_fields"],
        )

    def test_different_villages(self):
        result = self.run_case([
            document("DOC-001"),
            document("DOC-002", village="Kankipadu"),
        ])
        self.assertTrue(any(
            finding.get("field") == "village"
            for finding in result["conflicting_information"]
        ))

    def test_different_extents(self):
        result = self.run_case([
            document("DOC-001"),
            document("DOC-002", extent=250),
        ])
        self.assertTrue(any(
            finding.get("field") == "extent"
            and finding.get("status") == "conflict"
            for finding in result["verification_findings"]
        ))

    def test_missing_extent_units(self):
        result = self.run_case([
            document("DOC-001", extent_unit=None),
            document("DOC-002", extent_unit=None),
        ])
        self.assertTrue(any(
            item.get("field") == "extent_unit"
            for item in result["missing_evidence"]
        ))
        self.assertTrue(any(
            finding.get("status") == "unknown"
            and finding.get("field") == "extent"
            for finding in result["verification_findings"]
        ))

    def test_missing_ownership_details(self):
        result = self.run_case([
            document(
                "DOC-001",
                owner_name=None,
                seller_name=None,
                buyer_name=None,
            ),
        ])
        self.assertTrue(any(
            item.get("field") == "ownership_details"
            for item in result["missing_evidence"]
        ))

    def test_mortgage_without_release_evidence(self):
        result = self.run_case([
            document(
                "DOC-001",
                mortgage_entries=[{
                    "reference": "MORT-100",
                    "evidence": "Mortgage entry supplied",
                }],
            ),
        ])
        self.assertTrue(any(
            item.get("status") == "release_evidence_not_found"
            for item in result["financial_observations"]
        ))
        self.assertTrue(any(
            "does not establish" in limitation
            for limitation in result["limitations"]
        ))

    def test_mortgage_with_corresponding_release(self):
        result = self.run_case([
            document(
                "DOC-001",
                mortgage_entries=[{
                    "reference": "MORT-100",
                    "evidence": "Mortgage entry supplied",
                }],
            ),
            document(
                "DOC-002",
                release_entries=[{
                    "reference": "MORT-100",
                    "evidence": "Release entry supplied",
                }],
            ),
        ])
        self.assertTrue(any(
            item.get("status") == "release_reference_matched"
            for item in result["financial_observations"]
        ))

    def test_insufficient_evidence(self):
        result = self.run_case([
            {
                "document_id": "DOC-EMPTY",
                "document_type": "unknown",
                "facts": {},
            },
        ])
        self.assertEqual(
            result["property_matching"][0]["status"],
            "insufficient_evidence",
        )
        self.assertTrue(result["missing_evidence"])

    def test_missing_government_verification(self):
        result = self.run_case([
            document("DOC-001"),
        ])
        self.assertTrue(result["government_verification_requirements"])
        self.assertFalse(result["live_government_retrieval_performed"])
        self.assertTrue(all(
            item.get("access_mode") == "user_assisted"
            for item in result["government_verification_requirements"]
            if "access_mode" in item
        ))

    def test_provenance_is_preserved(self):
        result = self.run_case([
            document(
                "DOC-001",
                page_number=4,
                quotation="Survey number 123/2",
            ),
            document("DOC-002", survey_number="456/1"),
        ])
        references = result["property_matching"][0]["source_references"]
        self.assertEqual(references[0]["document_id"], "DOC-001")
        self.assertEqual(references[0]["page_number"], 4)
        self.assertEqual(
            references[0]["quotation"],
            "Survey number 123/2",
        )

    def test_result_is_json_serializable(self):
        result = self.run_case([
            document("DOC-001"),
        ])
        encoded = json.dumps(result)
        self.assertIsInstance(encoded, str)

    def test_empty_document_list(self):
        result = self.run_case([])
        self.assertEqual(result["property_matching"], [])
        self.assertTrue(result["missing_evidence"])
        self.assertFalse(result["live_government_retrieval_performed"])


if __name__ == "__main__":
    unittest.main()
