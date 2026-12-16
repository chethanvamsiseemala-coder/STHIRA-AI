"""Private document retrieval. Scope metadata to the caller before opening storage."""
from hashlib import sha256
from urllib.parse import urlsplit, parse_qs
from uuid import UUID

import httpx
from fastapi import HTTPException
from app.core.config import settings
from app.database.supabase_client import SupabaseClient
from app.services.investigation_service import get_investigation

FIELDS = "id,investigation_id,file_name,file_type,file_size,page_count,document_type,processing_status,created_at"
TTL = 120


def metadata(row):
    result = {k: row.get(k) for k in FIELDS.split(",")}
    result["document_id"] = result.pop("id")
    return result


async def list_documents(investigation_id, user, token, limit, offset):
    await get_investigation(investigation_id=investigation_id, current_user=user,
                            access_token=token)
    rows = await SupabaseClient(token).select(table="documents", params={
        "select": FIELDS, "user_id": f"eq.{user.id}",
        "investigation_id": f"eq.{investigation_id}",
        "order": "created_at.desc,id.desc", "limit": str(limit), "offset": str(offset)
    })
    return [metadata(row) for row in rows]


async def lookup(document_id, user, token, investigation_id=None):
    params = {"select": FIELDS + ",user_id,file_path,file_hash",
              "id": f"eq.{document_id}", "user_id": f"eq.{user.id}", "limit": "1"}
    if investigation_id is not None:
        params["investigation_id"] = f"eq.{investigation_id}"
    rows = await SupabaseClient(token).select(table="documents", params=params)
    if (not rows or rows[0]["user_id"] != str(user.id)
            or rows[0]["id"] != str(document_id)
            or (investigation_id is not None and rows[0]["investigation_id"] != str(investigation_id))):
        raise HTTPException(404, "Document not found")
    return rows[0]


def object_path(row):
    ext = settings.ALLOWED_FILE_TYPES.get(row["file_type"])
    if not ext or settings.DOCUMENTS_BUCKET != "property-documents":
        raise HTTPException(503, "Document storage configuration unavailable")
    path = f'{UUID(row["user_id"])}/{UUID(row["investigation_id"])}/{UUID(row["id"])}.{ext}'
    if row["file_path"] != path:
        raise HTTPException(409, "Document reference mismatch")
    return "property-documents/" + path


def storage():
    if not settings.SUPABASE_SECRET_KEY or not settings.SUPABASE_URL.startswith("https://"):
        raise HTTPException(503, "Storage unavailable")
    return httpx.AsyncClient(headers={"apikey": settings.SUPABASE_SECRET_KEY},
                             timeout=45, follow_redirects=False)


def check(response):
    if response.status_code == 404:
        raise HTTPException(404, "Stored document unavailable")
    if response.status_code != 200:
        raise HTTPException(502, "Storage operation failed")


async def get_document_bytes(document_id: UUID, user, token: str, *, investigation_id=None):
    """Returns (bytes, public metadata). Supply investigation_id when processing a case."""
    row = await lookup(document_id, user, token, investigation_id)
    path = object_path(row)
    limit = min(settings.MAX_UPLOAD_SIZE, 20 * 1024 * 1024)
    if not row["file_size"] or not 0 < row["file_size"] <= limit:
        raise HTTPException(409, "Invalid stored file size")
    url = f"{settings.SUPABASE_URL}/storage/v1/object/authenticated/{path}"
    data = bytearray()
    try:
        async with storage() as client:
            async with client.stream("GET", url) as response:
                check(response)
                async for chunk in response.aiter_bytes(65536):
                    if len(data) + len(chunk) > row["file_size"]:
                        raise HTTPException(502, "Document size mismatch")
                    data.extend(chunk)
    except httpx.RequestError as exc:
        raise HTTPException(503, "Storage unavailable") from exc
    if len(data) != row["file_size"] or sha256(data).hexdigest() != row["file_hash"]:
        raise HTTPException(502, "Document integrity check failed")
    return bytes(data), metadata(row)


async def signed_url(document_id, user, token):
    row = await lookup(document_id, user, token)
    path = object_path(row)
    base = settings.SUPABASE_URL
    target = f"{base}/storage/v1/object/sign/{path}"
    try:
        async with storage() as client:
            response = await client.post(target, json={"expiresIn": TTL})
        check(response)
        obj = response.json()
        link = urlsplit(obj.get("signedURL") or obj.get("signedUrl") or "")
        valid_paths = {f"/object/sign/{path}", f"/storage/v1/object/sign/{path}"}
        if (link.path not in valid_paths or not parse_qs(link.query).get("token")
                or (link.netloc and link.netloc != urlsplit(base).netloc)):
            raise ValueError()
    except httpx.RequestError as exc:
        raise HTTPException(503, "Storage unavailable") from exc
    except (AttributeError, TypeError, ValueError) as exc:
        raise HTTPException(502, "Invalid storage link response") from exc
    return {"document_id": document_id, "signed_url": target + "?" + link.query,
            "expires_in": TTL}
