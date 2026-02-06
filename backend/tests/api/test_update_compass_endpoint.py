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


class TestUpdateCompassEndpointHappyPath:
    """Happy path for PATCH /compass/{id}."""

    def test_single_section_returns_full_compass(
        self, client: TestClient, db_session: Session
    ) -> None:
        initial_payload = {
            "meeting": {"id": "m1", "date": "2025-03-15", "teamNotes": "old"},
            "household": {"id": "h1", "clients": []},
        }
        snapshot = _insert_draft_compass(db_session, payload=initial_payload)

        response = client.patch(
            f"/api/v1/compass/{snapshot.report_id}",
            json={"meeting": {"teamNotes": "updated"}},
        )

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == str(snapshot.report_id)
        assert body["status"] == "draft"
        assert body["meeting"]["teamNotes"] == "updated"
        assert body["meeting"]["id"] == "m1"
        assert body["household"]["id"] == "h1"
        assert "createdAt" in body
        assert "updatedAt" in body

    def test_multiple_sections_returns_all_updates(
        self, client: TestClient, db_session: Session
    ) -> None:
        initial_payload = {
            "meeting": {"id": "m1", "teamNotes": "old"},
            "household": {"id": "h1", "financialGoals": "old goals"},
        }
        snapshot = _insert_draft_compass(db_session, payload=initial_payload)

        response = client.patch(
            f"/api/v1/compass/{snapshot.report_id}",
            json={
                "meeting": {"teamNotes": "new notes"},
                "household": {"financialGoals": "retire at 60"},
            },
        )

        assert response.status_code == 200
        body = response.json()
        assert body["meeting"]["teamNotes"] == "new notes"
        assert body["household"]["financialGoals"] == "retire at 60"
        assert body["meeting"]["id"] == "m1"
        assert body["household"]["id"] == "h1"

    def test_meeting_agenda_replaces_array_entirely(
        self, client: TestClient, db_session: Session
    ) -> None:
        initial_payload = {
            "meetingAgenda": [{"topicNumber": 1, "title": "Old"}],
        }
        snapshot = _insert_draft_compass(db_session, payload=initial_payload)

        new_agenda = [
            {"topicNumber": 1, "title": "New"},
            {"topicNumber": 2, "title": "Added"},
        ]
        response = client.patch(
            f"/api/v1/compass/{snapshot.report_id}",
            json={"meetingAgenda": new_agenda},
        )

        assert response.status_code == 200
        body = response.json()
        assert body["meetingAgenda"] == new_agenda


class TestUpdateFinalizedCompassEndpoint:
    """PATCH finalized compass returns 400."""

    def test_finalized_compass_returns_400(
        self, client: TestClient, db_session: Session
    ) -> None:
        snapshot = _insert_draft_compass(db_session, status="finalized")

        response = client.patch(
            f"/api/v1/compass/{snapshot.report_id}",
            json={"meeting": {"teamNotes": "edit"}},
        )

        assert response.status_code == 400


class TestUpdateNonExistentCompassEndpoint:
    """PATCH non-existent compass returns 404."""

    def test_non_existent_compass_returns_404(self, client: TestClient) -> None:
        fake_id = str(uuid4())

        response = client.patch(
            f"/api/v1/compass/{fake_id}",
            json={"meeting": {"teamNotes": "edit"}},
        )

        assert response.status_code == 404
