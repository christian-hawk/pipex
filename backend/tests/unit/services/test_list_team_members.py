"""Unit tests for the list team members service function."""

from uuid import uuid4

from sqlalchemy.orm import Session

from src.db.models.auth.users import User
from src.services.team_members import list_team_members


def _create_user(
    db_session: Session,
    display_name: str = "Test User",
    role: str = "advisor",
    is_active: bool = True,
) -> User:
    """Helper to create a User in auth.users."""
    user = User(
        user_id=uuid4(),
        email=f"{uuid4().hex[:8]}@example.com",
        display_name=display_name,
        role=role,
        is_active=is_active,
    )
    db_session.add(user)
    db_session.flush()
    return user


class TestListTeamMembersActive:
    """US1: List all active team members."""

    def test_returns_active_users(self, db_session: Session) -> None:
        user = _create_user(db_session, display_name="Sarah Johnson")

        result = list_team_members(db_session)

        assert len(result) == 1
        assert result[0].user_id == user.user_id
        assert result[0].display_name == "Sarah Johnson"

    def test_excludes_inactive_users(self, db_session: Session) -> None:
        _create_user(db_session, display_name="Active User", is_active=True)
        _create_user(db_session, display_name="Inactive User", is_active=False)

        result = list_team_members(db_session)

        assert len(result) == 1
        assert result[0].display_name == "Active User"

    def test_returns_empty_when_no_users(self, db_session: Session) -> None:
        result = list_team_members(db_session)

        assert result == []


class TestListTeamMembersRoleFilter:
    """US2: Filter team members by role."""

    def test_filter_by_single_role(self, db_session: Session) -> None:
        _create_user(db_session, display_name="Advisor", role="advisor")
        _create_user(db_session, display_name="Ops", role="ops")

        result = list_team_members(db_session, roles=["advisor"])

        assert len(result) == 1
        assert result[0].display_name == "Advisor"

    def test_filter_by_multiple_roles(self, db_session: Session) -> None:
        _create_user(db_session, display_name="Advisor", role="advisor")
        _create_user(db_session, display_name="Ops", role="ops")
        _create_user(db_session, display_name="Admin", role="admin")

        result = list_team_members(db_session, roles=["advisor", "ops"])

        assert len(result) == 2
        names = {m.display_name for m in result}
        assert names == {"Advisor", "Ops"}

    def test_filter_no_match_returns_empty(self, db_session: Session) -> None:
        _create_user(db_session, display_name="Advisor", role="advisor")

        result = list_team_members(db_session, roles=["viewer"])

        assert result == []
