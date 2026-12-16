from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


InvestigationType = Literal[
    "full_investigation",
    "land_credibility",
    "land_rate",
    "legal_status",
    "deed_verification",
    "approvals",
    "tax",
    "mortgage",
]


class InvestigationCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    property_id: UUID

    investigation_type: InvestigationType = (
        "full_investigation"
    )


class InvestigationCreated(BaseModel):

    investigation_id: UUID

    property_id: UUID

    investigation_type: InvestigationType

    status: str

    progress: int = Field(ge=0, le=100)

    agents: list[str]


class InvestigationResponse(BaseModel):

    id: UUID

    property_id: UUID | None = None

    investigation_type: InvestigationType

    status: str

    progress: int

    summary: str | None = None

    risk_level: str | None = None

    submitted_inputs: dict = Field(
        default_factory=dict
    )

    created_at: datetime

    updated_at: datetime

    completed_at: datetime | None = None


class AgentTaskResponse(BaseModel):

    id: UUID

    investigation_id: UUID

    agent_name: str

    status: str

    progress: int

    attempts: int

    started_at: datetime | None = None

    completed_at: datetime | None = None

    created_at: datetime


class InvestigationStatus(BaseModel):

    investigation_id: UUID

    status: str

    progress: int

    total_tasks: int

    completed_tasks: int

    failed_tasks: int

    pending_tasks: int

    processing_tasks: int

    awaiting_user_tasks: int

    inaccessible_tasks: int

    skipped_tasks: int

    cancelled_tasks: int