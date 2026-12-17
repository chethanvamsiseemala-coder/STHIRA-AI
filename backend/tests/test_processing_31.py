"""Offline processing contract tests. No Gemini calls, authentication or storage writes."""
import unittest
from uuid import uuid4
from types import SimpleNamespace
from unittest.mock import patch, AsyncMock
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from app.api import processing as api
from app.services import document_processing as jobs


def sample():
    return {"pages":[{"page_number":1,"text":"Survey 25/2"}],
            "facts":{"survey_number":"25/2","extent":30,"seller_name":None,
                     "evidence":[{"field":"survey_number","page_number":1,"quote":"Survey 25/2"}]},
            "chunks":[{"page_number":1,"chunk_index":0,"content":"Survey 25/2"}],
            "document_type":"SALE DEED","ocr_used":True}


class ProcessingTests(unittest.TestCase):
    def setUp(self):
        app=FastAPI()
        app.include_router(api.router,prefix="/api/v1")
        self.user=SimpleNamespace(id=uuid4())
        self.doc, self.inv=uuid4(),uuid4()
        self.path=f"/api/v1/documents/{self.doc}/"
        app.dependency_overrides[api.identity]=lambda: (self.user,"test")
        self.client=TestClient(app)
        self.rpc=AsyncMock(side_effect=lambda job,action,*args: "claimed" if action=="claim" else "ok")
        self.db=AsyncMock()
        self.lookup=AsyncMock(return_value={"investigation_id":str(self.inv)})
        self.result=sample()
        self.read=AsyncMock(return_value=(b"test",{"file_type":"application/pdf"}))
        for p in [patch.object(jobs,"rpc",self.rpc), patch.object(jobs,"lookup",self.lookup),
                  patch.object(jobs,"SupabaseClient",return_value=self.db),
                  patch.object(jobs,"get_document_bytes",self.read),
                  patch.object(jobs,"extract",return_value=self.result),
                  patch.object(jobs,"embed",return_value=[[0.1]*768])]:
            p.start()
            self.addCleanup(p.stop)

    def test_process(self):
        response=self.client.post(self.path+"process")
        self.assertEqual(response.status_code,202)
        self.assertTrue(response.json()["started"])
        job,action,payload=self.rpc.await_args.args
        self.assertEqual(action,"finish")
        self.assertEqual(job["p_owner"],str(self.user.id))
        self.assertEqual(len(payload["chunks"][0]["embedding"]),768)
        self.assertEqual(payload["facts"][0]["quote"],"Survey 25/2")
        self.assertEqual(len(payload["facts"]),2)
        self.assertTrue(payload["warnings"])
        self.assertEqual(self.read.await_args.kwargs["investigation_id"],str(self.inv))

    def test_already_claimed(self):
        self.rpc.side_effect=None
        for state in ("processing","completed"):
            self.rpc.return_value=state
            self.assertFalse(self.client.post(self.path+"process").json()["started"])
        self.read.assert_not_called()

    def test_owner_lookup_required(self):
        self.lookup.side_effect=HTTPException(404,"Unavailable")
        self.assertEqual(self.client.post(self.path+"process").status_code,404)
        self.rpc.assert_not_called()

    def test_closed(self):
        self.rpc.side_effect=None
        self.rpc.return_value="closed"
        self.assertEqual(self.client.post(self.path+"process").status_code,409)

    def test_error_result(self):
        self.result["error"]="internal details"
        self.client.post(self.path+"process")
        self.assertEqual(self.rpc.await_args.args[1:],("fail",{"reason":"extracting"}))

    def test_bad_vector(self):
        for v in ([0]*768,[1]*767,[float("nan")]*768,[float("inf")]*768):
            with self.assertRaises(ValueError):
                jobs.attach([{}],[v])

    def test_batch_mismatch(self):
        with self.assertRaises(ValueError):
            jobs.attach([{}],[])

    def test_wrong_source(self):
        self.result["facts"]["evidence"][0]["quote"]="absent"
        self.assertNotIn("quote",jobs.prepare(self.result)["facts"][0])

    def test_no_chunks(self):
        self.result["chunks"]=[]
        with self.assertRaises(ValueError):
            jobs.prepare(self.result)

    def test_no_facts(self):
        self.result["facts"]={}
        self.assertTrue(jobs.prepare(self.result)["warnings"])

    def test_status(self):
        self.db.select.return_value=[{"processing_status":"processing","updated_at":"now",
            "metadata":{"processing":{"stage":"embedding","run":"private"}}}]
        data=self.client.get(self.path+"processing-status").json()
        self.assertEqual(data["stage"],"embedding")
        self.assertNotIn("run",data)

    def test_facts(self):
        self.db.select.return_value=[{"field_name":"extent","raw_value":30}]
        self.assertEqual(self.client.get(self.path+"facts").json()[0]["raw_value"],30)
        self.assertEqual(self.db.select.await_args.kwargs["params"]["user_id"],f"eq.{self.user.id}")
