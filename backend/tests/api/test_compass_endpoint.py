"""API tests for POST /compass endpoint."""

from uuid import uuid4

from src.db.models.compass.snapshots import CompassSnapshot


class TestCompassEndpointHappyPath:

    def test_valid_request_returns_201(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        response = client.post("/api/v1/compass", json={"activityId": activity_id})
        assert response.status_code == 201

    def test_response_contains_required_fields(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        response = client.post("/api/v1/compass", json={"activityId": activity_id})
        data = response.json()
        assert "id" in data
        assert "status" in data
        assert "meeting" in data
        assert "household" in data
        assert "createdAt" in data

    def test_response_status_is_draft(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        response = client.post("/api/v1/compass", json={"activityId": activity_id})
        data = response.json()
        assert data["status"] == "draft"

    def test_response_meeting_id_matches_input(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        response = client.post("/api/v1/compass", json={"activityId": activity_id})
        data = response.json()
        assert data["meeting"]["id"] == activity_id


class TestCompassEndpointErrors:

    def test_invalid_uuid_returns_422(self, client) -> None:
        response = client.post("/api/v1/compass", json={"activityId": "not-a-uuid"})
        assert response.status_code == 422

    def test_nonexistent_activity_returns_404(self, client) -> None:
        nonexistent_id = str(uuid4())
        response = client.post("/api/v1/compass", json={"activityId": nonexistent_id})
        assert response.status_code == 404


class TestCompassGracefulDegradation:

    def test_missing_external_data_still_returns_201(
        self, client, sample_meeting_with_household
    ) -> None:
        activity_id = str(sample_meeting_with_household.meeting_id)
        response = client.post("/api/v1/compass", json={"activityId": activity_id})
        assert response.status_code == 201

    def test_null_fields_when_external_data_unavailable(
        self, client, sample_meeting_with_household
    ) -> None:
        activity_id = str(sample_meeting_with_household.meeting_id)
        response = client.post("/api/v1/compass", json={"activityId": activity_id})
        data = response.json()
        assert data["household"]["netWorth"] is None
        assert data["household"]["clients"] == []
        assert data["household"]["accounts"] == []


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
