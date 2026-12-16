from fastapi import HTTPException

from app.database.supabase_client import SupabaseClient

from app.schemas.auth import AuthenticatedUser

from app.schemas.profile import (
    ProfileUpdate,
    ProfileResponse,
)


PROFILE_COLUMNS = (
    "id,full_name,phone,preferred_language,"
    "created_at,updated_at"
)


def build_profile_response(
    profile: dict,
    current_user: AuthenticatedUser,
) -> ProfileResponse:

    return ProfileResponse(
        **profile,
        email=current_user.email,
        email_verified=current_user.email_verified,
    )


async def get_user_profile(
    current_user: AuthenticatedUser,
    access_token: str,
) -> ProfileResponse:

    db = SupabaseClient(access_token)

    result = await db.select(
        table="profiles",
        params={
            "select": PROFILE_COLUMNS,
            "id": f"eq.{current_user.id}",
            "limit": "1",
        },
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="User profile not found",
        )

    return build_profile_response(
        result[0],
        current_user,
    )


async def update_user_profile(
    current_user: AuthenticatedUser,
    access_token: str,
    profile_data: ProfileUpdate,
) -> ProfileResponse:

    db = SupabaseClient(access_token)

    update_data = profile_data.model_dump(
        exclude_unset=True
    )

    result = await db.update(
        table="profiles",
        params={
            "id": f"eq.{current_user.id}",
            "select": PROFILE_COLUMNS,
        },
        payload=update_data,
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="User profile not found",
        )

    return build_profile_response(
        result[0],
        current_user,
    )