from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PaginationMeta(BaseModel):
    """Metadata for paginated responses."""

    model_config = ConfigDict(from_attributes=True)

    page: int = Field(ge=1, description="Current page number")
    page_size: int = Field(ge=1, le=100, description="Number of items per page")
    total_items: int = Field(ge=0, description="Total number of items")
    total_pages: int = Field(ge=0, description="Total number of pages")


class ErrorResponse(BaseModel):
    """Standard error response schema."""

    model_config = ConfigDict(from_attributes=True)

    detail: str = Field(description="Error message describing what went wrong")
    error_code: str | None = Field(default=None, description="Optional error code")
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp when error occurred",
    )


class HealthResponse(BaseModel):
    """Health check response schema."""

    model_config = ConfigDict(from_attributes=True)

    status: str = Field(description="Health status of the service")
    version: str = Field(description="API version")
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp of health check",
    )
