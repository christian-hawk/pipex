"""API tests for the GET /team-members endpoint."""

from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.db.models.auth.users import User


def _insert_user(
    db_session: Session,
    display_name: str = "Test User",
    role: str = "advisor",
    is_active: bool = True,
) -> User:
    """Insert a User into auth.users for testing."""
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


class TestListTeamMembersEndpoint:
    """US1: GET /team-members returns all active team members."""

    def test_returns_200_with_data_array(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_user(db_session, display_name="Sarah Johnson")

        response = client.get("/api/v1/team-members")

        assert response.status_code == 200
        body = response.json()
        assert "data" in body
        assert isinstance(body["data"], list)
        assert len(body["data"]) == 1

    def test_returns_camel_case_keys(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_user(db_session, display_name="Mike Chen")

        response = client.get("/api/v1/team-members")
        member = response.json()["data"][0]

        assert "userId" in member
        assert "displayName" in member
        assert "user_id" not in member
        assert "display_name" not in member

    def test_empty_returns_200_with_empty_data(
        self, client: TestClient
    ) -> None:
        response = client.get("/api/v1/team-members")

        assert response.status_code == 200
        body = response.json()
        assert body["data"] == []


class TestFilterTeamMembersByRole:
    """US2: GET /team-members?role= filters by role."""

    def test_filter_by_single_role(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_user(db_session, display_name="Advisor", role="advisor")
        _insert_user(db_session, display_name="Ops", role="ops")

        response = client.get("/api/v1/team-members?role=advisor")

        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["displayName"] == "Advisor"

    def test_filter_by_multiple_roles(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_user(db_session, display_name="Advisor", role="advisor")
        _insert_user(db_session, display_name="Ops", role="ops")
        _insert_user(db_session, display_name="Admin", role="admin")

        response = client.get("/api/v1/team-members?role=advisor&role=ops")

        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 2
        names = {m["displayName"] for m in data}
        assert names == {"Advisor", "Ops"}

    def test_invalid_role_returns_422(
        self, client: TestClient
    ) -> None:
        response = client.get("/api/v1/team-members?role=superadmin")

        assert response.status_code == 422
