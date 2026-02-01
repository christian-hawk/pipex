"""Pydantic schemas for Compass report creation and response."""

from uuid import UUID

from pydantic import BaseModel, Field


class CreateCompassRequest(BaseModel):
    activity_id: UUID = Field(..., alias="activityId")
