"""API tests for the POST /compass/{id}/refresh endpoint."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.db.models.compass.snapshots import CompassSnapshot
from src.db.models.external_data.households import Household
from src.db.models.external_data.meetings import Meeting
from src.services.compass import assemble_compass_payload


def _insert_compass(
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


class TestRefreshEndpointNotFound:
    """POST /compass/{id}/refresh with non-existent ID returns 404."""

    def test_non_existent_compass_returns_404(self, client: TestClient) -> None:
        fake_id = str(uuid4())

        response = client.post(f"/api/v1/compass/{fake_id}/refresh")

        assert response.status_code == 404
        body = response.json()
        assert fake_id in body["message"]


class TestRefreshEndpointFinalized:
    """POST /compass/{id}/refresh on finalized compass returns 400."""

    def test_finalized_compass_returns_400(
        self, client: TestClient, db_session: Session
    ) -> None:
        snapshot = _insert_compass(db_session, status="finalized")

        response = client.post(
            f"/api/v1/compass/{snapshot.report_id}/refresh"
        )

        assert response.status_code == 400
        body = response.json()
        assert "finalized" in body["message"].lower()


def _insert_compass_from_fixture(
    db_session: Session,
    fixture: dict,
    status: str = "draft",
) -> CompassSnapshot:
    """Create a snapshot with payload assembled from full fixture data."""
    meeting = fixture["meeting"]
    payload = assemble_compass_payload(db_session, meeting)
    snapshot = CompassSnapshot(
        report_id=uuid4(),
        meeting_id=meeting.meeting_id,
        trigger_type="manual",
        status=status,
        payload=payload,
    )
    db_session.add(snapshot)
    db_session.flush()
    return snapshot


class TestRefreshEndpointInvalidUUID:
    """POST /compass/{id}/refresh with invalid UUID returns 422."""

    def test_invalid_uuid_returns_422(self, client: TestClient) -> None:
        response = client.post("/api/v1/compass/not-a-uuid/refresh")

        assert response.status_code == 422


class TestRefreshEndpoint200WithChanges:
    """POST /compass/{id}/refresh 200 with changed external data."""

    def test_changed_data_returns_changed_fields(
        self,
        client: TestClient,
        db_session: Session,
        compass_full_fixture: dict,
    ) -> None:
        snapshot = _insert_compass_from_fixture(db_session, compass_full_fixture)

        household = compass_full_fixture["household"]
        household.net_worth = Decimal("999999.00")
        db_session.flush()

        response = client.post(
            f"/api/v1/compass/{snapshot.report_id}/refresh"
        )

        assert response.status_code == 200
        body = response.json()
        assert "changedFields" in body
        assert len(body["changedFields"]) == 1
        change = body["changedFields"][0]
        assert change["field"] == "household.netWorth.amount"
        assert change["to"] == 999999.0


class TestRefreshEndpoint200NoChanges:
    """POST /compass/{id}/refresh 200 with no external data changes."""

    def test_no_changes_returns_empty_list(
        self,
        client: TestClient,
        db_session: Session,
        compass_full_fixture: dict,
    ) -> None:
        snapshot = _insert_compass_from_fixture(db_session, compass_full_fixture)

        response = client.post(
            f"/api/v1/compass/{snapshot.report_id}/refresh"
        )

        assert response.status_code == 200
        body = response.json()
        assert body["changedFields"] == []


class TestRefreshEndpointCamelCase:
    """POST /compass/{id}/refresh response uses camelCase keys."""

    def test_response_keys_are_camel_case(
        self,
        client: TestClient,
        db_session: Session,
        compass_full_fixture: dict,
    ) -> None:
        snapshot = _insert_compass_from_fixture(db_session, compass_full_fixture)

        household = compass_full_fixture["household"]
        household.net_worth = Decimal("999999.00")
        db_session.flush()

        response = client.post(
            f"/api/v1/compass/{snapshot.report_id}/refresh"
        )

        body = response.json()
        assert "changedFields" in body
        assert "changed_fields" not in body
        change = body["changedFields"][0]
        assert "from" in change
        assert "from_" not in change
