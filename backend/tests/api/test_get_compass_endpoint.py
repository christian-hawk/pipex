"""API tests for GET /compass/{id} endpoint."""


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
