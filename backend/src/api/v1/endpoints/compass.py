"""Compass endpoints for creating and retrieving compass reports."""

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.compass import CompassListResponse, CompassUpdate, CreateCompassRequest
from src.schemas.common import PaginationMeta
from src.schemas.compass import RefreshResponse
from src.services.compass import (
    ActivityHasNoHouseholdError,
    ActivityNotFoundError,
    CompassAlreadyExistsError,
    CompassFinalizedError,
    CompassNotFoundError,
    SECTION_MAPPING,
    build_compass_response,
    compass_exists_for_meeting,
    create_compass as create_compass_service,
    get_activity_with_household,
    get_compass_by_id,
    list_compass_reports,
    refresh_compass,
    update_compass,
)

router = APIRouter()


@router.post("/compass", status_code=201)
def create_compass(
    request: CreateCompassRequest,
    db: Session = Depends(get_db),
) -> dict:
    try:
        meeting = get_activity_with_household(db, request.activity_id)
    except ActivityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ActivityHasNoHouseholdError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if compass_exists_for_meeting(db, meeting.meeting_id):
        raise HTTPException(
            status_code=409,
            detail=str(CompassAlreadyExistsError(meeting.meeting_id)),
        )

    snapshot = create_compass_service(db=db, meeting=meeting)

    return {
        "id": str(snapshot.report_id),
        "status": snapshot.status,
        "meeting": snapshot.payload.get("meeting", {}),
        "household": snapshot.payload.get("household", {}),
        "createdAt": snapshot.created_at.isoformat() if snapshot.created_at else None,
        "updatedAt": snapshot.updated_at.isoformat() if snapshot.updated_at else None,
        "finalizedAt": None,
    }


@router.get("/compass")
def list_compass(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    household_id: UUID | None = Query(None),
    client_id: UUID | None = Query(None),
    status: Literal["draft", "finalized"] | None = Query(None),
    db: Session = Depends(get_db),
) -> CompassListResponse:
    summaries, total = list_compass_reports(
        db,
        page=page,
        limit=limit,
        household_id=household_id,
        client_id=client_id,
        status=status,
    )
    total_pages = (total + limit - 1) // limit if total > 0 else 0
    pagination = PaginationMeta(
        page=page, limit=limit, total=total, total_pages=total_pages
    )
    return CompassListResponse(data=summaries, pagination=pagination)


@router.get("/compass/{report_id}")
def get_compass(
    report_id: UUID,
    sections: str | None = Query(None),
    db: Session = Depends(get_db),
) -> dict:
    parsed_sections = _parse_sections(sections)

    try:
        snapshot = get_compass_by_id(db, report_id)
    except CompassNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Compass not found") from exc
    return build_compass_response(snapshot, parsed_sections)


@router.patch("/compass/{report_id}")
def update_compass_endpoint(
    report_id: UUID,
    body: CompassUpdate,
    db: Session = Depends(get_db),
) -> dict:
    sections = body.model_dump(exclude_unset=True, by_alias=True)

    try:
        snapshot = update_compass(db, report_id, sections)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CompassFinalizedError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CompassNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return build_compass_response(snapshot)


@router.post("/compass/{report_id}/refresh")
def refresh_compass_endpoint(
    report_id: UUID,
    db: Session = Depends(get_db),
) -> dict:
    try:
        changes = refresh_compass(db, report_id)
    except CompassFinalizedError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CompassNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    response = RefreshResponse(
        changed_fields=[
            {"field": c["field"], "from_": c["from"], "to": c["to"]}
            for c in changes
        ]
    )
    return response.model_dump(by_alias=True)


def _parse_sections(sections: str | None) -> list[str] | None:
    """Parse and validate the comma-separated sections query parameter."""
    if sections is None:
        return None

    names = [s.strip() for s in sections.split(",") if s.strip()]
    if not names:
        return None

    valid_names = set(SECTION_MAPPING.keys())
    invalid = [n for n in names if n not in valid_names]
    if invalid:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid section names: {', '.join(invalid)}",
        )
    return names
