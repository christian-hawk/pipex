"""Pydantic schemas for Compass report creation and response."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class CreateCompassRequest(BaseModel):
    activity_id: UUID = Field(..., alias="activityId")


class DataFetchResult(BaseModel):
    status: Literal["success", "failed"]
    entities_created: int = Field(default=0, ge=0)
    errors: list[str] = Field(default_factory=list)
