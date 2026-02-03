"""POST /compass endpoint for creating compass reports."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.compass import CreateCompassRequest
from src.services.compass import (
    ActivityHasNoHouseholdError,
    ActivityNotFoundError,
    get_activity_with_household,
)

router = APIRouter()


@router.post("/compass", status_code=201)
def create_compass(
    request: CreateCompassRequest,
    db: Session = Depends(get_db),
) -> dict:
    try:
        get_activity_with_household(db, request.activity_id)
    except ActivityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ActivityHasNoHouseholdError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"status": "created"}
