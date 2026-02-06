"""Pydantic schemas for Household API responses."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.common import PaginationMeta


class HouseholdSummary(BaseModel):
    """Schema for HouseholdSummary response in API."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str = Field(description="Household UUID")
    name: str = Field(description="Household display name")
    client_names: list[str] = Field(
        serialization_alias="clientNames",
        description="List of member full names",
    )
    net_worth: Decimal | None = Field(
        serialization_alias="netWorth",
        description="Total household net worth",
    )
    advisor: str | None = Field(
        default="TeammateAI",
        description="Advisor name"
    )


class HouseholdListResponse(BaseModel):
    """Schema for paginated list of households."""

    model_config = ConfigDict(from_attributes=True)

    data: list[HouseholdSummary] = Field(description="List of households")
    pagination: PaginationMeta = Field(description="Pagination metadata")
