"""Compass endpoints for creating and retrieving compass reports."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.compass import CreateCompassRequest
from src.services.compass import (
    ActivityHasNoHouseholdError,
    ActivityNotFoundError,
    CompassAlreadyExistsError,
    CompassNotFoundError,
    SECTION_MAPPING,
    build_compass_response,
    compass_exists_for_meeting,
    create_compass as create_compass_service,
    get_activity_with_household,
    get_compass_by_id,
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


@router.get("/compass/{report_id}")
def get_compass(
    report_id: UUID,
    sections: str | None = Query(None),
    db: Session = Depends(get_db),
) -> dict:
    parsed_sections = _parse_sections(sections)

    try:
        snapshot = get_compass_by_id(db, report_id)
    except CompassNotFoundError:
        return JSONResponse(
            status_code=404,
            content={
                "error": "Not Found",
                "message": "Compass not found",
                "statusCode": 404,
            },
        )
    return build_compass_response(snapshot, parsed_sections)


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
