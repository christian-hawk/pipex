"""API tests for the PATCH /compass/{id} endpoint."""

from datetime import date
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting


def _insert_draft_compass(
    db_session: Session,
    payload: dict | None = None,
    status: str = "draft",
) -> CompassSnapshot:
    """Insert a CompassSnapshot with required meeting and household."""
    household = Household(household_id=uuid4(), name="Test Household")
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
        status=status,
        payload=payload or {},
    )
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


class TestUpdateCompassEndpointErrors:
    """Error responses for PATCH /compass/{id}."""

    def test_empty_body_returns_400(
        self, client: TestClient, db_session: Session
    ) -> None:
        snapshot = _insert_draft_compass(db_session)

        response = client.patch(
            f"/api/v1/compass/{snapshot.report_id}",
            json={},
        )

        assert response.status_code == 400

    def test_invalid_uuid_returns_422(self, client: TestClient) -> None:
        response = client.patch(
            "/api/v1/compass/not-a-uuid",
            json={"meeting": {"teamNotes": "test"}},
        )

        assert response.status_code == 422
