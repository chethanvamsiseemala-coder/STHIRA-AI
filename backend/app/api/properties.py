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

from app.schemas.property import (
    PropertyCreate,
    PropertyUpdate,
    PropertyResponse,
)

from app.services.property_service import (
    create_property,
    list_properties,
    get_property,
    update_property,
)


router = APIRouter(
    prefix="/properties",
    tags=["Property Management"],
)


@router.post(
    "",
    response_model=PropertyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_property(
    property_data: PropertyCreate,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await create_property(
        current_user=current_user,
        access_token=credentials.credentials,
        property_data=property_data,
    )


@router.get(
    "",
    response_model=list[PropertyResponse],
)
async def retrieve_properties(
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

    return await list_properties(
        current_user=current_user,
        access_token=credentials.credentials,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{property_id}",
    response_model=PropertyResponse,
)
async def retrieve_property(
    property_id: UUID,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await get_property(
        property_id=property_id,
        current_user=current_user,
        access_token=credentials.credentials,
    )


@router.patch(
    "/{property_id}",
    response_model=PropertyResponse,
)
async def modify_property(
    property_id: UUID,

    property_data: PropertyUpdate,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await update_property(
        property_id=property_id,
        current_user=current_user,
        access_token=credentials.credentials,
        property_data=property_data,
    )