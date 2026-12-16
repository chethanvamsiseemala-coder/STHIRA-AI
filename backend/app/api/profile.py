from fastapi import APIRouter, Depends

from fastapi.security import (
    HTTPAuthorizationCredentials,
)

from app.auth.dependencies import (
    bearer_scheme,
    get_current_user,
)

from app.schemas.auth import AuthenticatedUser

from app.schemas.profile import (
    ProfileResponse,
    ProfileUpdate,
)

from app.services.profile_service import (
    get_user_profile,
    update_user_profile,
)


router = APIRouter(
    prefix="/profile",
    tags=["User Profile"],
)


@router.get(
    "",
    response_model=ProfileResponse,
)
async def read_profile(
    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await get_user_profile(
        current_user=current_user,
        access_token=credentials.credentials,
    )


@router.patch(
    "",
    response_model=ProfileResponse,
)
async def edit_profile(
    profile_data: ProfileUpdate,

    current_user: AuthenticatedUser =
    Depends(get_current_user),

    credentials: HTTPAuthorizationCredentials =
    Depends(bearer_scheme),
):

    return await update_user_profile(
        current_user=current_user,
        access_token=credentials.credentials,
        profile_data=profile_data,
    )