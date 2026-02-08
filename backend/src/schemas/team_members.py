"""Pydantic schemas for team member listing responses."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TeamMemberSummary(BaseModel):
    """Active team member summary for form dropdown population."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    user_id: UUID = Field(serialization_alias="userId")
    display_name: str = Field(serialization_alias="displayName")


class TeamMemberListResponse(BaseModel):
    """List of active team members without pagination."""

    data: list[TeamMemberSummary] = Field(
        description="List of active team members"
    )
