"""API tests for POST /compass endpoint."""

from uuid import uuid4

from src.db.models.compass.snapshots import CompassSnapshot


class TestCompassEndpointErrors:

    def test_invalid_uuid_returns_422(self, client) -> None:
        response = client.post("/api/v1/compass", json={"activityId": "not-a-uuid"})
        assert response.status_code == 422

    def test_nonexistent_activity_returns_404(self, client) -> None:
        nonexistent_id = str(uuid4())
        response = client.post("/api/v1/compass", json={"activityId": nonexistent_id})
        assert response.status_code == 404


class TestCompassDuplicatePrevention:

    def test_existing_compass_returns_409(
        self, client, db_session, sample_meeting_with_household
    ) -> None:
        snapshot = CompassSnapshot(
            report_id=uuid4(),
            meeting_id=sample_meeting_with_household.meeting_id,
            trigger_type="manual",
            status="draft",
            payload={},
        )
        db_session.add(snapshot)
        db_session.flush()

        activity_id = str(sample_meeting_with_household.meeting_id)
        response = client.post("/api/v1/compass", json={"activityId": activity_id})
        assert response.status_code == 409
