"""Pydantic schemas for Compass report creation and response."""

from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CreateCompassRequest(BaseModel):
    activity_id: UUID = Field(..., alias="activityId")


class DataFetchResult(BaseModel):
    status: Literal["success", "failed"]
    activity_id: UUID | None = None
    entities_created: int = Field(default=0, ge=0)
    errors: list[str] = Field(default_factory=list)


class ClientResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    first_name: str = Field(..., alias="firstName")
    last_name: str = Field(..., alias="lastName")
    date_of_birth: date = Field(..., alias="dateOfBirth")
    date_of_retirement: date | None = Field(None, alias="dateOfRetirement")
    is_vulnerable: bool = Field(False, alias="isVulnerable")
    has_capacity_issues: bool = Field(False, alias="hasCapacityIssues")
    is_tax_sensitive: bool = Field(False, alias="isTaxSensitive")


class AccountResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    name: str
    balance: float = Field(..., ge=0)
    cumulative_distributions: float = Field(0, ge=0, alias="cumulativeDistributions")
    beneficiaries: list[dict] = Field(default_factory=list)
