from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class ProfileUpdate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    phone: str | None = Field(
        default=None,
        max_length=20,
    )

    preferred_language: Literal[
        "English",
        "Telugu",
        "Hindi",
    ] | None = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):

        if value is None or value == "":
            return None

        cleaned = (
            value.replace(" ", "")
            .replace("-", "")
        )

        if cleaned.startswith("+91"):
            cleaned = cleaned[3:]

        if (
            not cleaned.isascii()
            or not cleaned.isdigit()
            or len(cleaned) != 10
        ):
            raise ValueError(
                "Enter a valid 10-digit Indian phone number"
            )

        return cleaned

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "Provide at least one field to update"
            )

        if (
            "full_name" in self.model_fields_set
            and self.full_name is None
        ):
            raise ValueError(
                "Full name cannot be empty"
            )

        if (
            "preferred_language" in self.model_fields_set
            and self.preferred_language is None
        ):
            raise ValueError(
                "Preferred language cannot be empty"
            )

        return self


class ProfileResponse(BaseModel):

    id: UUID

    full_name: str | None = None

    email: str | None = None

    phone: str | None = None

    preferred_language: str

    email_verified: bool

    created_at: datetime

    updated_at: datetime