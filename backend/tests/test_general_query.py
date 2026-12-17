"""Offline regression tests for the authenticated general-query API."""

import unittest
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import AsyncMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import general_query as api


class GeneralQueryTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(api.router, prefix="/api/v1")

        self.user = SimpleNamespace(id=uuid4())
        app.dependency_overrides[api.identity] = (
            lambda: (self.user, "test-token")
        )

        self.client = TestClient(app)
        self.url = "/api/v1/general-query"

        self.chunk_id = str(uuid4())
        self.rows = [{
            "chunk_id": self.chunk_id,
            "content": (
                "An encumbrance certificate records "
                "registered transactions affecting a property."
            ),
            "source_name": "Verified Registration Guide",
            "source_url": "https://example.gov.in/guide",
            "document_title": "Registration Guide",
            "category": "registration",
            "jurisdiction": "Andhra Pradesh",
            "page_number": 2,
            "section_reference": "Section 2",
            "similarity": 0.85,
            "metadata": {},
        }]

        self.db = SimpleNamespace(
            rpc=AsyncMock(return_value=self.rows)
        )

        self.embedding = patch.object(
            api,
            "_generate_query_embedding",
            return_value=[0.1] * 768,
        )
        self.embedding.start()
        self.addCleanup(self.embedding.stop)

        self.database = patch.object(
            api,
            "SupabaseClient",
            return_value=self.db,
        )
        self.database.start()
        self.addCleanup(self.database.stop)

    def test_successful_grounded_answer(self):
        answer = {
            "answer": "An encumbrance certificate records registered transactions.",
            "citations": [{
                "chunk_id": self.chunk_id,
                "quote": "An encumbrance certificate records registered transactions affecting a property.",
                "source": "Verified Registration Guide",
                "jurisdiction": "Andhra Pradesh",
                "category": "registration",
            }],
            "limitations": [],
            "is_property_related": True,
        }

        with patch(
            "app.ai.general_assistant.answer_general_query",
            return_value=answer,
        ) as assistant:
            response = self.client.post(
                self.url,
                json={"question": "What is an encumbrance certificate?"},
            )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertFalse(data["insufficient_evidence"])
        self.assertEqual(data["citations"], answer["citations"])

        assistant.assert_called_once()
        passed_chunks = assistant.call_args.args[1]
        self.assertEqual(len(passed_chunks), 1)
        self.assertEqual(passed_chunks[0]["chunk_id"], self.chunk_id)

        self.db.rpc.assert_awaited_once()
        payload = self.db.rpc.await_args.kwargs["payload"]
        self.assertEqual(payload["filter_jurisdiction"], "Andhra Pradesh")
        self.assertEqual(payload["match_count"], 5)

    def test_frontend_cannot_supply_knowledge_chunks(self):
        response = self.client.post(
            self.url,
            json={
                "question": "What is an encumbrance certificate?",
                "knowledge_chunks": self.rows,
            },
        )

        self.assertEqual(response.status_code, 422)
        self.db.rpc.assert_not_called()

    def test_empty_question_rejected(self):
        for question in ("", "   "):
            response = self.client.post(
                self.url,
                json={"question": question},
            )
            self.assertEqual(response.status_code, 422)

        self.db.rpc.assert_not_called()

    def test_no_verified_chunks_returns_insufficient_evidence(self):
        self.db.rpc.return_value = []

        with patch(
            "app.ai.general_assistant.answer_general_query",
            return_value={
                "answer": (
                    "I do not have verified knowledge sources "
                    "available to provide a reliable explanation."
                ),
                "citations": [],
                "limitations": ["No valid knowledge chunks were supplied."],
                "is_property_related": True,
            },
        ) as assistant:
            response = self.client.post(
                self.url,
                json={"question": "What is an encumbrance certificate?"},
            )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["insufficient_evidence"])
        self.assertEqual(data["citations"], [])
        assistant.assert_called_once_with(
            "What is an encumbrance certificate?",
            [],
        )

    def test_telugu_property_question_is_supported(self):
        answer = {
            "answer": "సమర్పించిన ఆధారాల ప్రకారం వివరణ.",
            "citations": [{
                "chunk_id": self.chunk_id,
                "quote": self.rows[0]["content"],
                "source": "Verified Registration Guide",
                "jurisdiction": "Andhra Pradesh",
                "category": "registration",
            }],
            "limitations": [],
            "is_property_related": True,
        }

        with patch(
            "app.ai.general_assistant.answer_general_query",
            return_value=answer,
        ) as assistant:
            response = self.client.post(
                self.url,
                json={"question": "భూమి రిజిస్ట్రేషన్ అంటే ఏమిటి?"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["insufficient_evidence"])

        passed_question = assistant.call_args.args[0]
        self.assertIn("భూమి రిజిస్ట్రేషన్", passed_question)
        self.assertIn("Telugu", passed_question)

    def test_assistant_internal_error_is_not_exposed(self):
        with patch(
            "app.ai.general_assistant.answer_general_query",
            return_value={
                "answer": "Unable to generate.",
                "citations": [],
                "limitations": [
                    "General assistant failed: SECRET_DATABASE_ERROR"
                ],
                "is_property_related": True,
            },
        ):
            response = self.client.post(
                self.url,
                json={"question": "What is an encumbrance certificate?"},
            )

        self.assertEqual(response.status_code, 503)
        self.assertNotIn(
            "SECRET_DATABASE_ERROR",
            response.text,
        )

    def test_retrieval_error_is_sanitized(self):
        self.db.rpc.side_effect = RuntimeError(
            "SECRET_DATABASE_ERROR"
        )

        response = self.client.post(
            self.url,
            json={"question": "What is an encumbrance certificate?"},
        )

        self.assertEqual(response.status_code, 503)
        self.assertNotIn("SECRET_DATABASE_ERROR", response.text)

    def test_invalid_retrieval_record_is_rejected(self):
        self.db.rpc.return_value = [{
            "chunk_id": "not-a-uuid",
            "content": "Untrusted content",
            "source_name": "Unknown",
            "source_url": "https://example.gov.in",
            "jurisdiction": "Andhra Pradesh",
            "category": "registration",
        }]

        response = self.client.post(
            self.url,
            json={"question": "What is an encumbrance certificate?"},
        )

        self.assertEqual(response.status_code, 502)


if __name__ == "__main__":
    unittest.main()
