import unittest
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import uuid4
import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.api import document_reads as routes
from app.services import document_reader as r


class ReadTests(unittest.TestCase):
    def setUp(self):
        uid, iid, doc = [str(uuid4()) for _ in range(3)]
        self.iid, self.uid = iid, uid
        self.path = f"{uid}/{iid}/{doc}.pdf"
        self.url = "/api/v1/documents/" + doc
        self.row = dict(id=doc, user_id=uid, investigation_id=iid, file_name="Test File.pdf",
                        file_path=self.path, file_type="application/pdf", file_size=3,
                        file_hash=sha256(b"abc").hexdigest())
        self.db = AsyncMock()
        self.db.select.return_value = [self.row]
        self.requests = []
        self.data = b"abc"
        self.code = 200
        self.link = "/object/sign/property-documents/" + self.path + "?token=test"
        def mock(req):
            self.requests.append(req)
            if req.method == "POST":
                return httpx.Response(self.code, json={"signedURL": self.link})
            return httpx.Response(self.code, content=self.data)
        config = SimpleNamespace(ALLOWED_FILE_TYPES={"application/pdf":"pdf"},
            DOCUMENTS_BUCKET="property-documents", MAX_UPLOAD_SIZE=100,
            SUPABASE_URL="https://example.invalid")
        for p in [patch.object(r, "SupabaseClient", return_value=self.db),
                  patch.object(r, "settings", config),
                  patch.object(r, "get_investigation", AsyncMock()),
                  patch.object(r, "storage", lambda: httpx.AsyncClient(transport=httpx.MockTransport(mock)))]:
            p.start()
            self.addCleanup(p.stop)
        app=FastAPI()
        app.include_router(routes.router, prefix="/api/v1")
        app.dependency_overrides[routes.get_current_user]=lambda: SimpleNamespace(id=uid)
        app.dependency_overrides[routes.bearer_scheme]=lambda: SimpleNamespace(credentials="dummy")
        self.client=TestClient(app)

    def test_metadata(self):
        out=self.client.get(self.url)
        self.assertEqual(out.status_code,200)
        self.assertNotIn("file_path",out.json())
        self.assertEqual(out.json()["file_name"],"Test File.pdf")
    def test_list(self):
        out=self.client.get(f"/api/v1/investigations/{self.iid}/documents")
        self.assertEqual(len(out.json()),1)
        params=self.db.select.await_args.kwargs["params"]
        self.assertEqual(params["investigation_id"],"eq."+self.iid)
        self.assertEqual(params["user_id"],"eq."+self.uid)
    def test_download(self):
        out=self.client.get(self.url+"/download")
        self.assertEqual(out.content,b"abc")
        self.assertIn("Test%20File.pdf",out.headers["content-disposition"])
    def test_signed(self):
        out=self.client.get(self.url+"/signed-url")
        self.assertEqual(out.json()["expires_in"],120)
        self.assertIn("no-store",out.headers["cache-control"])
        self.assertTrue(out.json()["signed_url"].endswith(self.link))
    def test_missing(self):
        self.db.select.return_value=[]
        self.assertEqual(self.client.get(self.url+"/download").status_code,404)
        self.assertFalse(self.requests)
    def test_inconsistent_record(self):
        self.row["file_path"]="missing"
        self.assertEqual(self.client.get(self.url+"/signed-url").status_code,409)
        self.assertFalse(self.requests)
    def test_integrity(self):
        self.data=b"xyz"
        self.assertEqual(self.client.get(self.url+"/download").status_code,502)
    def test_size(self):
        self.data=b"abcd"
        self.assertEqual(self.client.get(self.url+"/download").status_code,502)
    def test_offline(self):
        self.code=503
        self.assertEqual(self.client.get(self.url+"/download").status_code,502)
    def test_missing_link(self):
        self.link=""
        self.assertEqual(self.client.get(self.url+"/signed-url").status_code,502)
