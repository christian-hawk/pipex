from pydantic import BaseModel, ConfigDict, Field


class ActivityResponse(BaseModel):
    """Schema for Activity response in API."""

    model_config = ConfigDict(from_attributes=True)

    activity_id: str = Field(description="Unique identifier for the activity")
    activity_name: str = Field(description="Name of the activity")
    activity_type: str = Field(description="Type of the activity")
    is_active: bool = Field(description="Whether the activity is active")
