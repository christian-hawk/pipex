"""Activities API endpoint.

This module provides the GET /activities endpoint for listing activities
with pagination support and filtering by client or household.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.activity import ActivityListResponse
from src.schemas.common import PaginationMeta
from src.services.activities import get_activities

router = APIRouter()

DEFAULT_PAGE = 1
DEFAULT_LIMIT = 20


@router.get("/activities", response_model=ActivityListResponse)
def list_activities(
    db: Session = Depends(get_db),
    page: int = Query(default=DEFAULT_PAGE, ge=1, description="Page number"),
    limit: int = Query(
        default=DEFAULT_LIMIT, ge=1, le=100, description="Items per page"
    ),
    client_email: str | None = Query(
        default=None, description="Filter by client email"
    ),
    client_id: UUID | None = Query(
        default=None, description="Filter by client ID"
    ),
    household_id: UUID | None = Query(
        default=None, description="Filter by household ID"
    ),
) -> ActivityListResponse:
    """Return a paginated list of activities.

    Activities are sorted by meeting date descending (newest first).
    Filters can be combined with AND logic.
    """
    activities, total = get_activities(
        db=db,
        page=page,
        limit=limit,
        client_email=client_email,
        client_id=client_id,
        household_id=household_id,
    )

    total_pages = 0 if total == 0 else (total + limit - 1) // limit

    pagination = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
    )

    return ActivityListResponse(data=activities, pagination=pagination)
