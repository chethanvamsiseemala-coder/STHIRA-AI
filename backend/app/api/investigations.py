from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)

from fastapi.security import (
    HTTPAuthorizationCredentials,
)

from app.auth.dependencies import (
    bearer_scheme,
    get_current_user,
)

from app.schemas.auth import AuthenticatedUser

from app.schemas.investigation import (
    InvestigationCreate,
    InvestigationCreated,
    InvestigationResponse,
    InvestigationStatus,
    AgentTaskResponse,
)

from app.services.investigation_service import (
    create_investigation,
    list_investigations,
    get_investigation,
    get_agent_tasks,
    get_investigation_status,
)


router = APIRouter(
    prefix="/investigations",
    tags=["Investigations"],
)


@router.post(
    "",
    response_model=InvestigationCreated,
    status_code=status.HTTP_201_CREATED,
)
async def start_investigation(
    investigation_data: InvestigationCreate,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await create_investigation(
        current_user=current_user,
        access_token=credentials.credentials,
        investigation_data=investigation_data,
    )


@router.get(
    "",
    response_model=list[InvestigationResponse],
)
async def investigation_history(
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
    ),

    offset: int = Query(
        default=0,
        ge=0,
    ),

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await list_investigations(
        current_user=current_user,
        access_token=credentials.credentials,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{investigation_id}",
    response_model=InvestigationResponse,
)
async def investigation_details(
    investigation_id: UUID,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await get_investigation(
        investigation_id=investigation_id,
        current_user=current_user,
        access_token=credentials.credentials,
    )


@router.get(
    "/{investigation_id}/status",
    response_model=InvestigationStatus,
)
async def investigation_progress(
    investigation_id: UUID,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await get_investigation_status(
        investigation_id=investigation_id,
        current_user=current_user,
        access_token=credentials.credentials,
    )


@router.get(
    "/{investigation_id}/tasks",
    response_model=list[AgentTaskResponse],
)
async def investigation_tasks(
    investigation_id: UUID,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await get_agent_tasks(
        investigation_id=investigation_id,
        current_user=current_user,
        access_token=credentials.credentials,
    )