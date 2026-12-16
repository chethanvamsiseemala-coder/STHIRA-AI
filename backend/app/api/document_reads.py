from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response
from fastapi.security import HTTPAuthorizationCredentials
from app.auth.dependencies import bearer_scheme, get_current_user
from app.schemas.auth import AuthenticatedUser
from app.services import document_reader as reader


def caller(response: Response, user: AuthenticatedUser = Depends(get_current_user),
           credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    response.headers["Cache-Control"] = "private, no-store"
    return user, credentials.credentials


router = APIRouter(tags=["Documents"])


@router.get("/investigations/{investigation_id}/documents")
async def documents(investigation_id: UUID, limit: int = Query(20, ge=1, le=100),
                    offset: int = Query(0, ge=0), identity=Depends(caller)):
    return await reader.list_documents(investigation_id, *identity, limit, offset)


@router.get("/documents/{document_id}")
async def document(document_id: UUID, identity=Depends(caller)):
    return reader.metadata(await reader.lookup(document_id, *identity))


@router.get("/documents/{document_id}/download", response_class=Response)
async def download(document_id: UUID, identity=Depends(caller)):
    data, info = await reader.get_document_bytes(document_id, *identity)
    filename = quote(info["file_name"], safe="")
    return Response(data, media_type=info["file_type"], headers={
        "Content-Disposition": "attachment; filename*=UTF-8''" + filename,
        "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


@router.get("/documents/{document_id}/signed-url")
async def signed_link(document_id: UUID, identity=Depends(caller)):
    return await reader.signed_url(document_id, *identity)
