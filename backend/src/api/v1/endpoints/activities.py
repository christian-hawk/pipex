"""Activities API endpoint.

This module provides the GET /activities endpoint for listing activities
with pagination support.
"""

from fastapi import APIRouter, Query

from src.schemas.activity import ActivityListResponse
from src.schemas.common import PaginationMeta

router = APIRouter()

DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 20


@router.get("/activities", response_model=ActivityListResponse)
def list_activities(
    page: int = Query(default=DEFAULT_PAGE, ge=1, description="Page number"),
    page_size: int = Query(
        default=DEFAULT_PAGE_SIZE, ge=1, le=100, description="Items per page"
    ),
) -> ActivityListResponse:
    """Return a paginated list of activities."""
    total_items = 0
    total_pages = 0 if total_items == 0 else (total_items + page_size - 1) // page_size

    pagination = PaginationMeta(
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=total_pages,
    )

    return ActivityListResponse(data=[], pagination=pagination)
