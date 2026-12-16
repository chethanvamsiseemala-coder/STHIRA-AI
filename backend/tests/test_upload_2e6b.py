import unittest
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import patch, AsyncMock
from io import BytesIO
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import httpx
from PIL import Image
import pymupdf
from app.api import documents as d

class UploadTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(d.router, prefix="/api/v1")
        self.uid, self.iid = uuid4(), uuid4()
        app.dependency_overrides[d.get_current_user] = lambda: SimpleNamespace(id=self.uid)
        app.dependency_overrides[d.bearer_scheme] = lambda: SimpleNamespace(credentials="test")
        self.client = TestClient(app)
        self.check = AsyncMock(return_value=SimpleNamespace(status="pending"))
        self.calls = []
        self.result = 201
        real = httpx.AsyncClient
        def fake(request):
            self.calls.append(request)
            return httpx.Response(self.result if request.url.path.endswith("/documents") else 200)
        def factory(**kw):
            return real(transport=httpx.MockTransport(fake), **kw)
        for p in [patch.object(d,"get_investigation",self.check),
                  patch.object(d.httpx,"AsyncClient",factory),
                  patch.object(d,"settings",SimpleNamespace(SUPABASE_URL="https://example.invalid",
                       SUPABASE_SECRET_KEY="fake", DOCUMENTS_BUCKET="property-documents",
                       ALLOWED_FILE_TYPES={"image/png":"png","application/pdf":"pdf"},
                       MAX_UPLOAD_SIZE=1024*1024))]:
            p.start()
            self.addCleanup(p.stop)
        out=BytesIO()
        Image.new("RGB",(4,4)).save(out,"PNG")
        self.img=out.getvalue()

    def send(self, data, mime="image/png"):
        return self.client.post("/api/v1/documents/upload",data={"investigation_id":str(self.iid)},
                                files={"file":("test",data,mime)})

    def test_png(self):
        r=self.send(self.img)
        self.assertEqual(r.status_code,201,r.text)
        self.assertEqual(len(self.calls),2)
        self.assertIn(f"/{self.uid}/{self.iid}/",self.calls[0].url.path)
    def test_pdf(self):
        with pymupdf.open() as pdf:
            pdf.new_page()
            pdf.new_page()
            self.assertEqual(self.send(pdf.tobytes(),"application/pdf").json()["page_count"],2)
    def test_empty(self):
        self.assertEqual(self.send(b"").status_code,422)
    def test_mismatch(self):
        self.assertEqual(self.send(self.img,"application/pdf").status_code,422)
    def test_size(self):
        d.settings.MAX_UPLOAD_SIZE=5
        self.assertEqual(self.send(self.img).status_code,413)
        self.assertFalse(self.calls)
    def test_type(self):
        self.assertEqual(self.send(b"abc","text/plain").status_code,415)
    def test_unavailable(self):
        self.check.side_effect=HTTPException(404,"Missing investigation")
        self.assertEqual(self.send(self.img).status_code,404)
        self.assertFalse(self.calls)
    def test_closed(self):
        self.check.return_value.status="completed"
        self.assertEqual(self.send(self.img).status_code,409)
    def test_cleanup(self):
        self.result=403
        self.assertEqual(self.send(self.img).status_code,502)
        self.assertEqual(self.calls[-1].method,"DELETE")
    def test_ambiguous(self):
        self.result=504
        self.assertEqual(self.send(self.img).status_code,502)
        self.assertEqual(len(self.calls),2)
