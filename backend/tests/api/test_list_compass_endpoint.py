"""API tests for the GET /compass list endpoint."""

from datetime import date
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting


def _insert_compass_fixture(db_session: Session) -> CompassSnapshot:
    """Insert a minimal CompassSnapshot with required Meeting and Household."""
    household = Household(household_id=uuid4(), name="Smith Household")
    db_session.add(household)
    db_session.flush()

    meeting = Meeting(
        meeting_id=uuid4(),
        household_id=household.household_id,
        meeting_type="investment",
        meeting_date=date(2025, 3, 15),
    )
    db_session.add(meeting)
    db_session.flush()

    snapshot = CompassSnapshot(
        report_id=uuid4(),
        meeting_id=meeting.meeting_id,
        trigger_type="manual",
        status="draft",
        payload={},
    )
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


class TestListCompassEndpoint:
    """US1: GET /compass returns paginated list."""

    def test_list_returns_200_with_correct_structure(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_compass_fixture(db_session)

        response = client.get("/api/v1/compass")

        assert response.status_code == 200
        body = response.json()
        assert "data" in body
        assert "pagination" in body
        assert isinstance(body["data"], list)
        assert len(body["data"]) == 1

    def test_list_empty_returns_200_with_empty_data(
        self, client: TestClient
    ) -> None:
        response = client.get("/api/v1/compass")

        assert response.status_code == 200
        body = response.json()
        assert body["data"] == []
        assert body["pagination"]["total"] == 0

    def test_list_uses_camel_case_keys(
        self, client: TestClient, db_session: Session
    ) -> None:
        _insert_compass_fixture(db_session)

        response = client.get("/api/v1/compass")

        body = response.json()
        summary = body["data"][0]
        assert "meetingDate" in summary
        assert "householdName" in summary
        assert "createdAt" in summary
        pagination = body["pagination"]
        assert "totalPages" in pagination
