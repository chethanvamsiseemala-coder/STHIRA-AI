from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


PropertyType = Literal[
    "agricultural_land",
    "open_plot",
    "apartment",
    "independent_house",
    "commercial",
]


ExtentUnit = Literal[
    "square_yards",
    "square_feet",
    "square_metres",
    "acres",
    "cents",
    "hectares",
]


class PropertyFields(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    property_name: str | None = Field(
        default=None, max_length=150
    )

    district: str | None = Field(
        default=None, max_length=100
    )

    mandal: str | None = Field(
        default=None, max_length=100
    )

    village: str | None = Field(
        default=None, max_length=100
    )

    locality: str | None = Field(
        default=None, max_length=200
    )

    survey_number: str | None = Field(
        default=None, max_length=100
    )

    subdivision: str | None = Field(
        default=None, max_length=100
    )

    lpm_number: str | None = Field(
        default=None, max_length=100
    )

    registration_number: str | None = Field(
        default=None, max_length=100
    )

    registration_year: int | None = Field(
        default=None, ge=1800
    )

    sro_name: str | None = Field(
        default=None, max_length=150
    )

    extent: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=18,
        decimal_places=6,
    )

    extent_unit: ExtentUnit | None = None

    seller_name: str | None = Field(
        default=None, max_length=200
    )

    asking_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=18,
        decimal_places=2,
    )

    @field_validator("registration_year")
    @classmethod
    def validate_year(cls, value):

        if value is not None:
            if value > datetime.now().year:
                raise ValueError(
                    "Registration year cannot be in the future"
                )

        return value


class PropertyCreate(PropertyFields):

    property_type: PropertyType

    state: Literal["Andhra Pradesh"] = "Andhra Pradesh"

    @model_validator(mode="after")
    def validate_property(self):

        if bool(self.extent is not None) != bool(
            self.extent_unit is not None
        ):
            raise ValueError(
                "Provide both extent and extent unit"
            )

        if not any([
            self.property_name,
            self.survey_number,
            self.registration_number,
            self.lpm_number,
            self.locality,
            self.village,
        ]):
            raise ValueError(
                "Provide a property name, location "
                "or property identifier"
            )

        return self


class PropertyUpdate(PropertyFields):

    property_type: PropertyType | None = None

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "Provide at least one field to update"
            )

        if (
            "property_type" in self.model_fields_set
            and self.property_type is None
        ):
            raise ValueError(
                "Property type cannot be empty"
            )

        return self


class PropertyResponse(PropertyFields):

    id: UUID

    user_id: UUID

    property_type: PropertyType

    state: str

    additional_details: dict = Field(
        default_factory=dict
    )

    created_at: datetime

    updated_at: datetime