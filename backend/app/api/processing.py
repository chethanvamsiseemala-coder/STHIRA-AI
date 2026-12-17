from uuid import UUID
from fastapi import APIRouter, BackgroundTasks, Depends, Response
from fastapi.security import HTTPAuthorizationCredentials
from app.auth.dependencies import bearer_scheme, get_current_user
from app.schemas.auth import AuthenticatedUser
from app.services import document_processing as jobs

router = APIRouter(prefix="/documents", tags=["Document processing"])


def identity(response: Response, user: AuthenticatedUser = Depends(get_current_user),
             credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    response.headers["Cache-Control"]="private, no-store"
    return user, credentials.credentials


@router.post("/{document_id}/process", status_code=202)
async def start(document_id: UUID, background: BackgroundTasks, session=Depends(identity)):
    return await jobs.start(document_id,*session,background)


@router.get("/{document_id}/processing-status")
async def status(document_id: UUID, session=Depends(identity)):
    return await jobs.status(document_id,*session)


@router.get("/{document_id}/facts")
async def facts(document_id: UUID, session=Depends(identity)):
    user,token=session
    await jobs.lookup(document_id,user,token)
    return await jobs.SupabaseClient(token).select(table="extracted_facts",params={
        "user_id":f"eq.{user.id}", "document_id":f"eq.{document_id}",
        "select":"field_name,raw_value,page_number,supporting_quote,extraction_method",
        "order":"field_name.asc"})
