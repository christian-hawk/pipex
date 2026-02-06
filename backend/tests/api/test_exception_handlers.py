"""Integration tests for global exception handlers ensuring consistent error format."""

from uuid import uuid4

from src.db.models.compass.snapshots import CompassSnapshot


class TestErrorResponseFormat:
    """Verify all error responses follow the ErrorResponse schema."""

    def test_not_found_returns_error_response_format(self, client) -> None:
        nonexistent_id = str(uuid4())
        response = client.post("/api/v1/compass", json={"activityId": nonexistent_id})

        assert response.status_code == 404
        data = response.json()
        assert data["error"] == "Not Found"
        assert "Activity not found" in data["message"]
        assert data["statusCode"] == 404

    def test_body_validation_error_returns_error_response_format(self, client) -> None:
        response = client.post("/api/v1/compass", json={"activityId": "not-a-uuid"})

        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Unprocessable Content"
        assert data["statusCode"] == 422
        assert "message" in data

    def test_path_validation_error_returns_error_response_format(self, client) -> None:
        response = client.get("/api/v1/compass/not-a-uuid")

        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Unprocessable Content"
        assert data["statusCode"] == 422
        assert "message" in data

    def test_conflict_returns_error_response_format(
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
        data = response.json()
        assert data["error"] == "Conflict"
        assert data["statusCode"] == 409
        assert "message" in data

    def test_get_compass_not_found_returns_error_response_format(self, client) -> None:
        random_id = str(uuid4())
        response = client.get(f"/api/v1/compass/{random_id}")

        assert response.status_code == 404
        data = response.json()
        assert data["error"] == "Not Found"
        assert data["message"] == "Compass not found"
        assert data["statusCode"] == 404

    def test_invalid_sections_returns_error_response_format(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        post_response = client.post("/api/v1/compass", json={"activityId": activity_id})
        compass_id = post_response.json()["id"]

        response = client.get(f"/api/v1/compass/{compass_id}?sections=invalidSection")

        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "Unprocessable Content"
        assert "invalidSection" in data["message"]
        assert data["statusCode"] == 422

    def test_error_response_has_exactly_three_keys(self, client) -> None:
        nonexistent_id = str(uuid4())
        response = client.post("/api/v1/compass", json={"activityId": nonexistent_id})

        data = response.json()
        assert set(data.keys()) == {"error", "message", "statusCode"}
