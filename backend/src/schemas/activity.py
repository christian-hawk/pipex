from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.common import PaginationMeta


class MeetingType(str, Enum):
    """Enum for meeting types."""

    INVESTMENT = "investment"
    WEALTH_COACHING = "wealth_coaching"


class Activity(BaseModel):
    """Schema for Activity response in API."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str = Field(description="Activity UUID")
    household_id: str = Field(serialization_alias="householdId")
    meeting_type: MeetingType = Field(serialization_alias="meetingType")
    meeting_date: date = Field(serialization_alias="meetingDate")
    client_names: list[str] = Field(serialization_alias="clientNames")


class ActivityListResponse(BaseModel):
    """Schema for paginated list of activities."""

    model_config = ConfigDict(from_attributes=True)

    data: list[Activity] = Field(description="List of activities")
    pagination: PaginationMeta = Field(description="Pagination metadata")
