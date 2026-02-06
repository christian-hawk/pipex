"""Team member endpoints for listing active users."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.team_members import TeamMemberListResponse
from src.services.team_members import list_team_members

router = APIRouter()


@router.get("/team-members")
def list_team_members_endpoint(
    db: Session = Depends(get_db),
) -> TeamMemberListResponse:
    """List active team members for form dropdown population."""
    members = list_team_members(db)
    return TeamMemberListResponse(data=members)
