"""Compass endpoints for creating and retrieving compass reports."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.compass import CreateCompassRequest
from src.services.compass import (
    ActivityHasNoHouseholdError,
    ActivityNotFoundError,
    CompassAlreadyExistsError,
    CompassNotFoundError,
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
    db: Session = Depends(get_db),
) -> dict:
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
    return build_compass_response(snapshot)
