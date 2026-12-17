import json
import unittest
from unittest.mock import AsyncMock, patch
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from app.api import document_chat as chat


class ChatTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(chat.router, prefix="/api/v1")
        app.dependency_overrides[chat.identity] = lambda: (object(), "test")
        self.client = TestClient(app)
        self.inv = str(uuid4())
        self.path = "/api/v1/investigations/"+self.inv+"/ask"
        self.row = dict(chunk_id=str(uuid4()), document_id=str(uuid4()),
                        page_number=1, investigation_id=self.inv, content="Survey 125/2")
        self.cite = {k:self.row[k] for k in ("chunk_id","document_id","page_number")}
        self.cite["quote"] = "Survey 125/2"
        self.access = self.enterContext(patch.object(chat,"get_investigation",new_callable=AsyncMock))
        self.embed = self.enterContext(patch.object(chat,"embed_query",return_value=[0.1]*768))
        self.db = self.enterContext(patch.object(chat,"SupabaseClient"))
        self.rpc = AsyncMock(return_value=[self.row])
        self.db.return_value.rpc = self.rpc
        self.gen = self.enterContext(patch("app.rag.answer_generator.generate_text"))

    def post(self, question="Survey number?"):
        self.gen.return_value = json.dumps(dict(answer="125/2", citations=[self.cite],
                                                insufficient_evidence=False))
        return self.client.post(self.path,json={"question":question})

    def test_cited(self):
        r = self.post()
        self.assertEqual(r.json()["citations"],[self.cite])
        self.db.assert_called_once_with("test")
        self.assertEqual(self.rpc.await_args.kwargs["payload"]["filter_investigation_id"],self.inv)

    def test_blank(self):
        self.assertEqual(self.post("  ").status_code,422)

    def test_denied(self):
        self.access.side_effect = HTTPException(404,"Missing")
        self.assertEqual(self.post().status_code,404)
        self.embed.assert_not_called()

    def test_wrong_case(self):
        self.row["investigation_id"] = str(uuid4())
        self.assertEqual(self.post().status_code,502)
        self.gen.assert_not_called()

    def test_empty(self):
        self.rpc.return_value = []
        self.assertTrue(self.post().json()["insufficient_evidence"])
        self.gen.assert_not_called()

    def test_bad_quote(self):
        self.cite["quote"] = "Invented"
        r = self.post().json()
        self.assertTrue(r["insufficient_evidence"])
        self.assertNotIn("125/2",r["answer"])

    def test_ai_error(self):
        self.gen.side_effect = RuntimeError("private detail")
        r = self.post()
        self.assertEqual(r.status_code,503)
        self.assertNotIn("private detail",r.text)
