"""Activities API endpoint.

This module provides the GET /activities endpoint for listing activities
with pagination support.
"""

from fastapi import APIRouter, Query

from src.schemas.activity import ActivityListResponse
from src.schemas.common import PaginationMeta

router = APIRouter()

DEFAULT_PAGE = 1
DEFAULT_LIMIT = 20


@router.get("/activities", response_model=ActivityListResponse)
def list_activities(
    page: int = Query(default=DEFAULT_PAGE, ge=1, description="Page number"),
    limit: int = Query(
        default=DEFAULT_LIMIT, ge=1, le=100, description="Items per page"
    ),
    client_email: str | None = Query(
        default=None, description="Filter by client email"
    ),
    client_id: str | None = Query(
        default=None, description="Filter by client ID"
    ),
    household_id: str | None = Query(
        default=None, description="Filter by household ID"
    ),
) -> ActivityListResponse:
    """Return a paginated list of activities."""
    total = 0
    total_pages = 0 if total == 0 else (total + limit - 1) // limit

    pagination = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
    )

    return ActivityListResponse(data=[], pagination=pagination)
