from uuid import UUID

from fastapi import HTTPException

from pydantic import ValidationError

from app.database.supabase_client import SupabaseClient

from app.schemas.auth import AuthenticatedUser

from app.schemas.property import (
    PropertyCreate,
    PropertyUpdate,
    PropertyResponse,
)


async def create_property(
    current_user: AuthenticatedUser,
    access_token: str,
    property_data: PropertyCreate,
) -> PropertyResponse:

    db = SupabaseClient(access_token)

    payload = property_data.model_dump(
        mode="json"
    )

    payload["user_id"] = str(current_user.id)

    result = await db.insert(
        table="properties",
        payload=payload,
    )

    if not result:
        raise HTTPException(
            status_code=502,
            detail="Unable to create property",
        )

    return PropertyResponse.model_validate(
        result[0]
    )


async def list_properties(
    current_user: AuthenticatedUser,
    access_token: str,
    limit: int = 20,
    offset: int = 0,
) -> list[PropertyResponse]:

    db = SupabaseClient(access_token)

    result = await db.select(
        table="properties",
        params={
            "select": "*",
            "user_id": f"eq.{current_user.id}",
            "order": "created_at.desc,id.desc",
            "limit": str(limit),
            "offset": str(offset),
        },
    )

    return [
        PropertyResponse.model_validate(item)
        for item in result
    ]


async def get_property(
    property_id: UUID,
    current_user: AuthenticatedUser,
    access_token: str,
) -> PropertyResponse:

    db = SupabaseClient(access_token)

    result = await db.select(
        table="properties",
        params={
            "select": "*",
            "id": f"eq.{property_id}",
            "user_id": f"eq.{current_user.id}",
            "limit": "1",
        },
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Property not found",
        )

    return PropertyResponse.model_validate(
        result[0]
    )


async def update_property(
    property_id: UUID,
    current_user: AuthenticatedUser,
    access_token: str,
    property_data: PropertyUpdate,
) -> PropertyResponse:

    existing = await get_property(
        property_id=property_id,
        current_user=current_user,
        access_token=access_token,
    )

    update_data = property_data.model_dump(
        mode="json",
        exclude_unset=True,
    )

    existing_data = existing.model_dump(
        mode="json",
        include=set(PropertyCreate.model_fields),
    )

    merged_data = {
        **existing_data,
        **update_data,
    }

    try:

        PropertyCreate.model_validate(
            merged_data
        )

    except ValidationError as exc:

        raise HTTPException(
            status_code=422,
            detail=exc.errors()[0]["msg"],
        ) from exc

    db = SupabaseClient(access_token)

    result = await db.update(
        table="properties",
        params={
            "id": f"eq.{property_id}",
            "user_id": f"eq.{current_user.id}",
            "select": "*",
        },
        payload=update_data,
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Property not found",
        )

    return PropertyResponse.model_validate(
        result[0]
    )