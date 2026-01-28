"""Households API endpoint.

This module provides the GET /households endpoint for listing households
with pagination support and filtering by client.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.common import PaginationMeta
from src.schemas.household import HouseholdListResponse
from src.services.households import get_households

router = APIRouter()

DEFAULT_PAGE = 1
DEFAULT_LIMIT = 20


@router.get("/households", response_model=HouseholdListResponse)
def list_households(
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
) -> HouseholdListResponse:
    """Return a paginated list of households.

    Households are sorted by name ascending (A-Z).
    Filters can be combined with AND logic.
    """
    households, total = get_households(
        db=db,
        page=page,
        limit=limit,
        client_email=client_email,
        client_id=client_id,
    )

    total_pages = 0 if total == 0 else (total + limit - 1) // limit

    pagination = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
    )

    return HouseholdListResponse(data=households, pagination=pagination)
