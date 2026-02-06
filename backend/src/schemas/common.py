from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PaginationMeta(BaseModel):
    """Metadata for paginated responses."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    page: int = Field(ge=1, description="Current page number")
    limit: int = Field(ge=1, le=100, description="Number of items per page")
    total: int = Field(ge=0, description="Total number of items")
    total_pages: int = Field(
        ge=0, description="Total number of pages", serialization_alias="totalPages"
    )


class ErrorResponse(BaseModel):
    """Standard error response schema aligned with OpenAPI ErrorResponse."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    error: str = Field(description="Error type")
    message: str = Field(description="Human-readable error message")
    status_code: int = Field(
        description="HTTP status code",
        serialization_alias="statusCode",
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
