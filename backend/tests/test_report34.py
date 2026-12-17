import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.api import review33 as r
from app.api import report34


class ReportTests(unittest.TestCase):

    def setUp(self):
        self.uid = uuid4()
        self.case = uuid4()
        self.pid = uuid4()

        self.prop = {
            "property_type": "open_plot",
            "district": "Krishna",
            "village": "Gannavaram",
            "survey_number": "125/2",
        }

        self.rows = [{
            "title": "Survey number comparison",
            "category": "property_identity",
            "field": "survey_number",
            "status": "discrepancy",
            "severity": "high",
            "explanation": "Survey numbers differ.",
            "recommended_action": "Check original records.",
            "details": {
                "evidence": [{
                    "document_id": str(uuid4()),
                    "field": "survey_number",
                    "page_number": 1,
                    "quote": "Survey No. 125/3",
                }]
            },
        }]

        app = FastAPI()
        app.include_router(report34.router)

        app.dependency_overrides[r.identity] = lambda: (
            SimpleNamespace(id=self.uid), "test"
        )

        self.client = TestClient(app)
        self.path = f"/investigations/{self.case}/report"

        self.access = self.enterContext(
            patch.object(
                r, "get_investigation",
                new_callable=AsyncMock
            )
        )

        self.access.return_value = SimpleNamespace(
            property_id=self.pid
        )

        self.db = self.enterContext(
            patch.object(r, "SupabaseClient")
        ).return_value

        self.db.select = AsyncMock(
            side_effect=lambda table, params: {
                "properties": [self.prop],
                "findings": self.rows,
            }[table]
        )

    def test_pdf_download(self):
        response = self.client.get(self.path)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.content.startswith(b"%PDF-"))
        self.assertGreater(len(response.content), 1000)
        self.assertEqual(
            response.headers["content-type"],
            "application/pdf"
        )
        self.assertIn(
            str(self.case),
            response.headers["content-disposition"]
        )
        self.assertEqual(
            response.headers["cache-control"],
            "private, no-store"
        )

    def test_no_findings(self):
        self.rows.clear()
        self.assertEqual(
            self.client.get(self.path).status_code, 409
        )

    def test_cross_user_denied(self):
        self.access.side_effect = HTTPException(
            404, "Investigation not found"
        )
        self.assertEqual(
            self.client.get(self.path).status_code, 404
        )
        self.db.select.assert_not_called()

    def test_owner_filters(self):
        self.assertEqual(
            self.client.get(self.path).status_code, 200
        )
        for call in self.db.select.await_args_list:
            self.assertEqual(
                call.kwargs["params"]["user_id"],
                f"eq.{self.uid}"
            )

    def test_missing_property(self):
        self.access.return_value = SimpleNamespace(
            property_id=None
        )
        self.assertEqual(
            self.client.get(self.path).status_code, 409
        )

    def test_evidence_preserved(self):
        with patch.object(
            report34,
            "generate_investigation_report",
            return_value=b"%PDF-test"
        ) as generator:
            self.assertEqual(
                self.client.get(self.path).status_code, 200
            )
            data = generator.call_args.args[0]
            self.assertIn(
                "Survey No. 125/3", data["evidence"][0]
            )
            self.assertIn("Page: 1", data["evidence"][0])
            self.assertEqual(
                data["findings"][0]["status"], "discrepancy"
            )
            self.assertIn(
                "Check original records.",
                data["recommendations"]
            )
