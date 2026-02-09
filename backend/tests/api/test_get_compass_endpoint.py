"""API tests for GET /compass/{id} endpoint."""

from uuid import uuid4


class TestGetCompassEndpoint:

    def test_get_compass_returns_200_with_full_payload(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        post_response = client.post("/api/v1/compass", json={"activityId": activity_id})
        compass_id = post_response.json()["id"]

        response = client.get(f"/api/v1/compass/{compass_id}")
        assert response.status_code == 200

        data = response.json()
        expected_keys = {
            "id", "status", "meeting", "household",
            "lastMeetingRecap", "meetingAgenda",
            "createdAt", "updatedAt", "finalizedAt",
        }
        assert expected_keys == set(data.keys())
        assert data["meeting"]["teamNotes"] == "Review portfolio allocation"
        assert data["id"] == compass_id

    def test_get_draft_compass_has_null_finalized_at(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        post_response = client.post("/api/v1/compass", json={"activityId": activity_id})
        compass_id = post_response.json()["id"]

        response = client.get(f"/api/v1/compass/{compass_id}")
        data = response.json()
        assert data["status"] == "draft"
        assert data["finalizedAt"] is None

    def test_get_nonexistent_compass_returns_404(self, client) -> None:
        random_id = str(uuid4())
        response = client.get(f"/api/v1/compass/{random_id}")
        assert response.status_code == 404

        data = response.json()
        assert data["error"] == "Not Found"
        assert data["message"] == "Compass not found"
        assert data["statusCode"] == 404

    def test_get_compass_invalid_uuid_returns_422(self, client) -> None:
        response = client.get("/api/v1/compass/not-a-uuid")
        assert response.status_code == 422


class TestGetCompassSectionsEndpoint:

    def test_sections_filter_returns_only_requested(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        post_response = client.post("/api/v1/compass", json={"activityId": activity_id})
        compass_id = post_response.json()["id"]

        response = client.get(f"/api/v1/compass/{compass_id}?sections=meeting")
        assert response.status_code == 200

        data = response.json()
        assert "meeting" in data
        assert "household" not in data
        assert "meetingAgenda" not in data

    def test_sub_household_section_nested(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        post_response = client.post("/api/v1/compass", json={"activityId": activity_id})
        compass_id = post_response.json()["id"]

        response = client.get(f"/api/v1/compass/{compass_id}?sections=clients")
        assert response.status_code == 200

        data = response.json()
        assert "household" in data
        assert "clients" in data["household"]
        assert "meeting" not in data

    def test_invalid_section_name_returns_422(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        post_response = client.post("/api/v1/compass", json={"activityId": activity_id})
        compass_id = post_response.json()["id"]

        response = client.get(f"/api/v1/compass/{compass_id}?sections=invalidSection")
        assert response.status_code == 422

    def test_empty_string_sections_returns_full_payload(
        self, client, compass_full_fixture
    ) -> None:
        activity_id = str(compass_full_fixture["meeting"].meeting_id)
        post_response = client.post("/api/v1/compass", json={"activityId": activity_id})
        compass_id = post_response.json()["id"]

        response = client.get(f"/api/v1/compass/{compass_id}?sections=")
        assert response.status_code == 200

        data = response.json()
        expected_keys = {
            "id", "status", "meeting", "household",
            "lastMeetingRecap", "meetingAgenda",
            "createdAt", "updatedAt", "finalizedAt",
        }
        assert expected_keys == set(data.keys())
