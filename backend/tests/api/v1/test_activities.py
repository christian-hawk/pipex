"""Tests for the activities endpoint.

These tests verify the /api/v1/activities endpoint behavior following TDD principles.
"""

from fastapi.testclient import TestClient


class TestActivitiesEndpoint:
    """Test suite for the activities list endpoint."""

    def test_get_activities_returns_200(self, client: TestClient) -> None:
        """Verify that the activities endpoint returns HTTP 200 status code."""
        response = client.get("/api/v1/activities")

        assert response.status_code == 200

    def test_get_activities_response_has_data_field(
        self, client: TestClient
    ) -> None:
        """Verify that the response contains data field."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        assert "data" in json_response
        assert isinstance(json_response["data"], list)

    def test_get_activities_response_has_pagination_field(
        self, client: TestClient
    ) -> None:
        """Verify that the response contains pagination metadata."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        assert "pagination" in json_response
        pagination = json_response["pagination"]
        assert "page" in pagination
        assert "page_size" in pagination
        assert "total_items" in pagination
        assert "total_pages" in pagination

    def test_get_activities_default_pagination_values(
        self, client: TestClient
    ) -> None:
        """Verify default pagination values when no params provided."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        pagination = json_response["pagination"]
        assert pagination["page"] == 1
        assert pagination["page_size"] == 20

    def test_get_activities_with_custom_page(self, client: TestClient) -> None:
        """Verify that page query parameter is respected."""
        response = client.get("/api/v1/activities?page=2")
        json_response = response.json()

        pagination = json_response["pagination"]
        assert pagination["page"] == 2

    def test_get_activities_with_custom_page_size(
        self, client: TestClient
    ) -> None:
        """Verify that page_size query parameter is respected."""
        response = client.get("/api/v1/activities?page_size=50")
        json_response = response.json()

        pagination = json_response["pagination"]
        assert pagination["page_size"] == 50

    def test_get_activities_returns_empty_list_when_no_data(
        self, client: TestClient
    ) -> None:
        """Verify that endpoint returns empty list when no activities exist."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        assert json_response["data"] == []
        assert json_response["pagination"]["total_items"] == 0

    def test_get_activities_invalid_page_zero(self, client: TestClient) -> None:
        """Verify that page=0 returns 422 validation error."""
        response = client.get("/api/v1/activities?page=0")

        assert response.status_code == 422

    def test_get_activities_invalid_page_negative(self, client: TestClient) -> None:
        """Verify that page=-1 returns 422 validation error."""
        response = client.get("/api/v1/activities?page=-1")

        assert response.status_code == 422

    def test_get_activities_invalid_page_size_zero(self, client: TestClient) -> None:
        """Verify that page_size=0 returns 422 validation error."""
        response = client.get("/api/v1/activities?page_size=0")

        assert response.status_code == 422

    def test_get_activities_invalid_page_size_negative(
        self, client: TestClient
    ) -> None:
        """Verify that page_size=-1 returns 422 validation error."""
        response = client.get("/api/v1/activities?page_size=-1")

        assert response.status_code == 422

    def test_get_activities_invalid_page_type(self, client: TestClient) -> None:
        """Verify that page='abc' returns 422 validation error."""
        response = client.get("/api/v1/activities?page=abc")

        assert response.status_code == 422
