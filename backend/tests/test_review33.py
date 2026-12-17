import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from app.api import review33 as r


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.prop = dict(property_type="open_plot",district="Krishna",village="Gannavaram",survey_number="125/2")
        self.docs = [dict(id=str(uuid4()),processing_status="completed",document_type="SALE DEED") for _ in range(2)]
        self.facts = [dict(document_id=d["id"],field_name=k,raw_value=v,page_number=1,supporting_quote=str(v))
                      for d in self.docs for k,v in self.prop.items() if k!="property_type"]
        app = FastAPI()
        app.include_router(r.router)
        self.uid = uuid4()
        app.dependency_overrides[r.identity] = lambda: (SimpleNamespace(id=self.uid),"test")
        self.client = TestClient(app)
        self.path = "/investigations/"+str(uuid4())
        self.access = self.enterContext(patch.object(r,"get_investigation",new_callable=AsyncMock))
        self.access.return_value=SimpleNamespace(property_id=uuid4())
        self.db = self.enterContext(patch.object(r,"SupabaseClient")).return_value
        self.db.select=AsyncMock(side_effect=lambda table,params: {
            "properties":[self.prop],"documents":self.docs,"extracted_facts":self.facts,"findings":[]}[table])
        self.save = self.enterContext(patch.object(r,"save",new_callable=AsyncMock))

    def post(self):
        return self.client.post(self.path+"/verify")

    def test_match(self):
        rows=self.post().json()["findings"]
        self.assertEqual(rows[0]["status"],"verified_match")
        self.save.assert_awaited_once()
        self.assertEqual(self.save.await_args.args[0],str(self.uid))

    def test_conflict(self):
        self.facts[-1].update(raw_value="999",supporting_quote="999")
        rows=self.post().json()["findings"]
        item=next(x for x in rows if x["field"]=="survey_number")
        self.assertEqual(item["status"],"discrepancy")
        self.assertEqual(len(item["details"]["evidence"]),2)

    def test_single(self):
        self.docs.pop()
        self.assertFalse(self.post().json()["cross_document"])

    def test_missing(self):
        self.facts.clear()
        self.assertEqual(self.post().json()["findings"][0]["status"],"insufficient_evidence")

    def test_pending(self):
        self.docs[0]["processing_status"]="uploaded"
        self.assertEqual(self.post().status_code,409)
        self.save.assert_not_awaited()

    def test_unauthorized_case(self):
        self.access.side_effect=HTTPException(404,"Missing")
        self.assertEqual(self.post().status_code,404)
        self.db.select.assert_not_called()
        self.save.assert_not_awaited()

    def test_mortgage(self):
        self.facts.append(dict(document_id=self.docs[0]["id"],field_name="mortgage_entries",
                               raw_value=[{"reference":"M123"}]))
        row=self.post().json()["findings"][-1]
        self.assertEqual(row["status"],"insufficient_evidence")
        self.assertEqual(row["details"]["engine_status"],"release_evidence_not_found")

    def test_checklists(self):
        for kind in ("open_plot","agricultural_land","commercial","independent_house","apartment"):
            self.prop["property_type"]=kind
            self.assertGreater(self.client.get(self.path+"/checklist").json()["total_items"],0)
            self.assertFalse(self.client.get(self.path+"/sources").json()["live_retrieval_performed"])

    def test_history(self):
        self.assertEqual(self.client.get(self.path+"/findings").json()["findings"],[])
        self.assertEqual(self.db.select.await_args.kwargs["params"]["user_id"],"eq."+str(self.uid))
