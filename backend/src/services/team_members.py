"""Team member listing service for form dropdown population."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.db.models.auth.users import User
from src.schemas.team_members import TeamMemberSummary


def list_team_members(
    db: Session, roles: list[str] | None = None
) -> list[TeamMemberSummary]:
    """Return active team members, optionally filtered by role.

    Args:
        db: Database session.
        roles: Filter by one or more roles. Returns all if None.

    Returns:
        List of active team member summaries.
    """
    query = (
        select(
            User.user_id,
            User.display_name,
        )
        .where(User.is_active.is_(True))
    )

    if roles:
        query = query.where(User.role.in_(roles))

    rows = db.execute(query).all()
    return [TeamMemberSummary.model_validate(row) for row in rows]
