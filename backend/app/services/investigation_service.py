from collections import Counter
from uuid import UUID

from fastapi import HTTPException

from app.database.supabase_client import SupabaseClient

from app.schemas.auth import AuthenticatedUser

from app.schemas.investigation import (
    InvestigationCreate,
    InvestigationCreated,
    InvestigationResponse,
    InvestigationStatus,
    AgentTaskResponse,
)

from app.services.property_service import get_property


INVESTIGATION_COLUMNS = (
    "id,property_id,investigation_type,"
    "status,progress,summary,risk_level,"
    "submitted_inputs,created_at,"
    "updated_at,completed_at"
)


TASK_COLUMNS = (
    "id,investigation_id,agent_name,"
    "status,progress,attempts,"
    "started_at,completed_at,created_at"
)


async def create_investigation(
    current_user: AuthenticatedUser,
    access_token: str,
    investigation_data: InvestigationCreate,
) -> InvestigationCreated:

    await get_property(
        property_id=investigation_data.property_id,
        current_user=current_user,
        access_token=access_token,
    )

    db = SupabaseClient(access_token)

    result = await db.rpc(
        function_name="create_investigation",
        payload={
            "p_property_id": str(
                investigation_data.property_id
            ),
            "p_investigation_type":
                investigation_data.investigation_type,
        },
    )

    if not result:
        raise HTTPException(
            status_code=502,
            detail="Unable to create investigation",
        )

    return InvestigationCreated.model_validate(
        result
    )


async def list_investigations(
    current_user: AuthenticatedUser,
    access_token: str,
    limit: int = 20,
    offset: int = 0,
) -> list[InvestigationResponse]:

    db = SupabaseClient(access_token)

    result = await db.select(
        table="investigations",
        params={
            "select": INVESTIGATION_COLUMNS,
            "user_id": f"eq.{current_user.id}",
            "order": "created_at.desc,id.desc",
            "limit": str(limit),
            "offset": str(offset),
        },
    )

    return [
        InvestigationResponse.model_validate(item)
        for item in result
    ]


async def get_investigation(
    investigation_id: UUID,
    current_user: AuthenticatedUser,
    access_token: str,
) -> InvestigationResponse:

    db = SupabaseClient(access_token)

    result = await db.select(
        table="investigations",
        params={
            "select": INVESTIGATION_COLUMNS,
            "id": f"eq.{investigation_id}",
            "user_id": f"eq.{current_user.id}",
            "limit": "1",
        },
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found",
        )

    return InvestigationResponse.model_validate(
        result[0]
    )


async def get_agent_tasks(
    investigation_id: UUID,
    current_user: AuthenticatedUser,
    access_token: str,
) -> list[AgentTaskResponse]:

    await get_investigation(
        investigation_id=investigation_id,
        current_user=current_user,
        access_token=access_token,
    )

    db = SupabaseClient(access_token)

    result = await db.select(
        table="agent_tasks",
        params={
            "select": TASK_COLUMNS,
            "investigation_id":
                f"eq.{investigation_id}",
            "user_id": f"eq.{current_user.id}",
            "order": "created_at.asc,id.asc",
        },
    )

    return [
        AgentTaskResponse.model_validate(item)
        for item in result
    ]


async def get_investigation_status(
    investigation_id: UUID,
    current_user: AuthenticatedUser,
    access_token: str,
) -> InvestigationStatus:

    investigation = await get_investigation(
        investigation_id=investigation_id,
        current_user=current_user,
        access_token=access_token,
    )

    db = SupabaseClient(access_token)

    tasks = await db.select(
        table="agent_tasks",
        params={
            "select": "status",
            "investigation_id":
                f"eq.{investigation_id}",
            "user_id": f"eq.{current_user.id}",
        },
    )

    counts = Counter(
        task["status"] for task in tasks
    )

    return InvestigationStatus(
        investigation_id=investigation_id,
        status=investigation.status,
        progress=investigation.progress,
        total_tasks=len(tasks),
        completed_tasks=counts["completed"],
        failed_tasks=counts["failed"],
        pending_tasks=(
            counts["pending"] + counts["queued"]
        ),
        processing_tasks=counts["processing"],
        awaiting_user_tasks=counts["awaiting_user"],
        inaccessible_tasks=counts["inaccessible"],
        skipped_tasks=counts["skipped"],
        cancelled_tasks=counts["cancelled"],
    )