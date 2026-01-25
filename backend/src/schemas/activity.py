from pydantic import BaseModel, ConfigDict, Field

from src.schemas.common import PaginationMeta


class ActivityResponse(BaseModel):
    """Schema for Activity response in API."""

    model_config = ConfigDict(from_attributes=True)

    activity_id: str = Field(description="Unique identifier for the activity")
    activity_name: str = Field(description="Name of the activity")
    activity_type: str = Field(description="Type of the activity")
    is_active: bool = Field(description="Whether the activity is active")


class ActivityListResponse(BaseModel):
    """Schema for paginated list of activities."""

    model_config = ConfigDict(from_attributes=True)

    data: list[ActivityResponse] = Field(description="List of activities")
    pagination: PaginationMeta = Field(description="Pagination metadata")
