"""STHIRA AI 2E.6B: private upload. No AI processing in this route."""
from hashlib import sha256
from io import BytesIO
import logging
from pathlib import PurePosixPath
from uuid import UUID, uuid4

import httpx
import pymupdf
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials
from PIL import Image
from starlette.concurrency import run_in_threadpool

from app.auth.dependencies import bearer_scheme, get_current_user
from app.core.config import settings
from app.schemas.auth import AuthenticatedUser
from app.services.investigation_service import get_investigation

router = APIRouter(prefix="/documents", tags=["Documents"])
log = logging.getLogger(__name__)
FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}


def validate_content(data: bytes, mime: str):
    try:
        if mime == "application/pdf":
            if not data.startswith(b"%PDF-"):
                raise ValueError()
            with pymupdf.open(stream=data, filetype="pdf") as doc:
                if doc.needs_pass or doc.page_count < 1:
                    raise ValueError()
                return doc.page_count
        with Image.open(BytesIO(data)) as image:
            if FORMATS.get(image.format) != mime or image.width * image.height > 25000000:
                raise ValueError()
            image.verify()
        with Image.open(BytesIO(data)) as image:
            image.load()
        return 1
    except Exception as exc:
        raise HTTPException(422, "Use a readable unlocked PDF or matching JPEG, PNG or WebP image up to 25 megapixels.") from exc


async def store(row, data):
    base = settings.SUPABASE_URL
    bucket = settings.DOCUMENTS_BUCKET
    key = settings.SUPABASE_SECRET_KEY
    if not key or not base.startswith("https://") or bucket != "property-documents":
        raise HTTPException(503, "Private storage is not configured")
    path = row["file_path"]
    async with httpx.AsyncClient(headers={"apikey": key}, timeout=45) as client:
        try:
            upload = await client.post(
                f"{base}/storage/v1/object/{bucket}/{path}", content=data,
                headers={"Content-Type": row["file_type"], "x-upsert": "false"})
            if not upload.is_success:
                raise HTTPException(502, "Storage rejected the upload")
            saved = await client.post(
                f"{base}/rest/v1/documents", json=row,
                headers={"Prefer": "return=minimal"})
        except httpx.RequestError as exc:
            log.error("Check upload state for document %s", row["id"])
            raise HTTPException(503, "Upload outcome unknown. Check before retrying.") from exc
        if saved.is_success:
            return
        # Only compensate for definite rejection. An ambiguous timeout could have committed.
        if saved.status_code in (400, 401, 403, 404, 409, 422):
            try:
                removed = await client.request("DELETE", f"{base}/storage/v1/object/{bucket}",
                                               json={"prefixes": [path]})
                if not removed.is_success:
                    log.error("Check orphaned object for %s", row["id"])
            except httpx.RequestError:
                log.error("Cleanup unconfirmed for %s", row["id"])
        else:
            log.error("Reconcile document %s", row["id"])
        raise HTTPException(502, "Document registration failed. Check server logs.")


@router.post("/upload", status_code=201)
async def upload_document(
    investigation_id: UUID = Form(...),
    file: UploadFile = File(...),
    user: AuthenticatedUser = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    try:
        investigation = await get_investigation(
            investigation_id=investigation_id, current_user=user,
            access_token=credentials.credentials)
        if investigation.status not in {"pending", "awaiting_user"}:
            raise HTTPException(409, "This investigation is not accepting uploads")
        mime = file.content_type or ""
        ext = settings.ALLOWED_FILE_TYPES.get(mime)
        if not ext:
            raise HTTPException(415, "Choose PDF, JPEG, PNG or WebP")
        limit = min(settings.MAX_UPLOAD_SIZE, 20 * 1024 * 1024)
        if limit <= 0:
            raise HTTPException(503, "Invalid upload limit")
        if file.size is not None and file.size > limit:
            raise HTTPException(413, "File exceeds upload limit")
        data = await file.read(limit + 1)
        if len(data) > limit:
            raise HTTPException(413, "File exceeds upload limit")
        if not data:
            raise HTTPException(422, "Empty file")
    finally:
        await file.close()
    pages = await run_in_threadpool(validate_content, data, mime)
    doc_id = str(uuid4())
    name = PurePosixPath((file.filename or "document").replace(chr(92), "/")).stem
    name = "".join(c for c in name if c.isprintable()).strip()[:140] or "document"
    row = dict(id=doc_id, user_id=str(user.id), investigation_id=str(investigation_id),
               file_name=f"{name}.{ext}", file_type=mime, file_size=len(data),
               file_path=f"{user.id}/{investigation_id}/{doc_id}.{ext}",
               file_hash=sha256(data).hexdigest(), page_count=pages,
               processing_status="uploaded")
    await store(row, data)
    return dict(document_id=doc_id, investigation_id=investigation_id,
                file_name=row["file_name"], file_size=len(data), file_type=mime,
                page_count=pages, processing_status="uploaded")
