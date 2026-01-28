"""Tests for the activities endpoint.

These tests verify the /api/v1/activities endpoint behavior following TDD principles.
"""

import re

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
        assert "limit" in pagination
        assert "total" in pagination
        assert "totalPages" in pagination

    def test_get_activities_default_pagination_values(
        self, client: TestClient
    ) -> None:
        """Verify default pagination values when no params provided."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        pagination = json_response["pagination"]
        assert pagination["page"] == 1
        assert pagination["limit"] == 20

    def test_get_activities_with_custom_page(self, client: TestClient) -> None:
        """Verify that page query parameter is respected."""
        response = client.get("/api/v1/activities?page=2")
        json_response = response.json()

        pagination = json_response["pagination"]
        assert pagination["page"] == 2

    def test_get_activities_with_custom_limit(
        self, client: TestClient
    ) -> None:
        """Verify that limit query parameter is respected."""
        response = client.get("/api/v1/activities?limit=50")
        json_response = response.json()

        pagination = json_response["pagination"]
        assert pagination["limit"] == 50

    def test_get_activities_returns_empty_list_when_no_data(
        self, client: TestClient
    ) -> None:
        """Verify that endpoint returns empty list when no activities exist."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 0

    def test_get_activities_invalid_page_zero(self, client: TestClient) -> None:
        """Verify that page=0 returns 422 validation error."""
        response = client.get("/api/v1/activities?page=0")

        assert response.status_code == 422

    def test_get_activities_invalid_page_negative(self, client: TestClient) -> None:
        """Verify that page=-1 returns 422 validation error."""
        response = client.get("/api/v1/activities?page=-1")

        assert response.status_code == 422

    def test_get_activities_invalid_limit_zero(self, client: TestClient) -> None:
        """Verify that limit=0 returns 422 validation error."""
        response = client.get("/api/v1/activities?limit=0")

        assert response.status_code == 422

    def test_get_activities_invalid_limit_negative(
        self, client: TestClient
    ) -> None:
        """Verify that limit=-1 returns 422 validation error."""
        response = client.get("/api/v1/activities?limit=-1")

        assert response.status_code == 422

    def test_get_activities_invalid_page_type(self, client: TestClient) -> None:
        """Verify that page='abc' returns 422 validation error."""
        response = client.get("/api/v1/activities?page=abc")

        assert response.status_code == 422

    def test_get_activities_with_client_email_filter(
        self, client: TestClient
    ) -> None:
        """Verify that client_email query parameter is accepted."""
        response = client.get(
            "/api/v1/activities?client_email=test@example.com"
        )

        assert response.status_code == 200

    def test_get_activities_with_client_id_filter(
        self, client: TestClient
    ) -> None:
        """Verify that client_id query parameter is accepted."""
        response = client.get(
            "/api/v1/activities?client_id=550e8400-e29b-41d4-a716-446655440000"
        )

        assert response.status_code == 200

    def test_get_activities_with_household_id_filter(
        self, client: TestClient
    ) -> None:
        """Verify that household_id query parameter is accepted."""
        response = client.get(
            "/api/v1/activities?household_id=550e8400-e29b-41d4-a716-446655440001"
        )

        assert response.status_code == 200

    def test_get_activities_with_multiple_filters(
        self, client: TestClient
    ) -> None:
        """Verify that multiple filter parameters can be combined."""
        response = client.get(
            "/api/v1/activities"
            "?client_email=test@example.com"
            "&client_id=550e8400-e29b-41d4-a716-446655440000"
            "&household_id=550e8400-e29b-41d4-a716-446655440001"
            "&page=1"
            "&limit=10"
        )

        assert response.status_code == 200


class TestActivitiesWithData:
    """Test suite for activities endpoint with sample data."""

    def test_get_activities_returns_data_with_all_fields(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify activities contain all required fields per OpenAPI spec."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        assert len(json_response["data"]) == 3
        activity = json_response["data"][0]
        assert "id" in activity
        assert "householdId" in activity
        assert "meetingType" in activity
        assert "meetingDate" in activity
        assert "clientNames" in activity

    def test_get_activities_sorted_by_date_descending(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify activities are sorted by meetingDate descending (newest first)."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        dates = [a["meetingDate"] for a in json_response["data"]]
        assert dates == sorted(dates, reverse=True)

    def test_get_activities_client_names_aggregated(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify clientNames contains full names of all participants."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        activity = json_response["data"][0]
        assert len(activity["clientNames"]) == 2
        assert "John Smith" in activity["clientNames"]
        assert "Jane Smith" in activity["clientNames"]

    def test_get_activities_pagination_total_accurate(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify pagination total reflects actual record count."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        assert json_response["pagination"]["total"] == 3
        assert json_response["pagination"]["totalPages"] == 1

    def test_get_activities_filter_by_client_email(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify filtering by client_email returns matching activities."""
        response = client.get(
            "/api/v1/activities?client_email=john.smith@example.com"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["pagination"]["total"] == 3

    def test_get_activities_filter_by_household_id(
        self, client: TestClient, sample_meetings: list, sample_household
    ) -> None:
        """Verify filtering by household_id returns matching activities."""
        response = client.get(
            f"/api/v1/activities?household_id={sample_household.household_id}"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["pagination"]["total"] == 3

    def test_get_activities_filter_by_nonexistent_household(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify filtering by non-existent household returns empty."""
        response = client.get(
            "/api/v1/activities?household_id=00000000-0000-0000-0000-000000000000"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 0

    def test_get_activities_combined_filters(
        self, client: TestClient, sample_meetings: list, sample_household
    ) -> None:
        """Verify combined filters use AND logic."""
        response = client.get(
            f"/api/v1/activities"
            f"?household_id={sample_household.household_id}"
            f"&client_email=john.smith@example.com"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["pagination"]["total"] == 3


class TestActivitiesValidation:
    """Test suite for input validation."""

    def test_invalid_uuid_household_id_returns_422(
        self, client: TestClient
    ) -> None:
        """Verify invalid UUID format returns 422."""
        response = client.get("/api/v1/activities?household_id=not-a-uuid")

        assert response.status_code == 422

    def test_invalid_uuid_client_id_returns_422(
        self, client: TestClient
    ) -> None:
        """Verify invalid client_id UUID format returns 422."""
        response = client.get("/api/v1/activities?client_id=not-a-uuid")

        assert response.status_code == 422

    def test_limit_exceeds_max_returns_422(self, client: TestClient) -> None:
        """Verify limit > 100 returns 422."""
        response = client.get("/api/v1/activities?limit=101")

        assert response.status_code == 422


class TestActivitiesPagination:
    """Test suite for pagination behavior with larger datasets."""

    def test_pagination_returns_correct_slice(
        self, client: TestClient, sample_meetings_for_pagination: list
    ) -> None:
        """Verify page=2&limit=2 returns correct slice (items 3-4)."""
        response = client.get("/api/v1/activities?page=2&limit=2")
        json_response = response.json()

        assert response.status_code == 200
        assert len(json_response["data"]) == 2
        pagination = json_response["pagination"]
        assert pagination["page"] == 2
        assert pagination["limit"] == 2
        assert pagination["total"] == 5
        assert pagination["totalPages"] == 3

    def test_pagination_page_exceeds_available_returns_empty(
        self, client: TestClient, sample_meetings_for_pagination: list
    ) -> None:
        """Verify requesting page beyond available returns empty array."""
        response = client.get("/api/v1/activities?page=10&limit=2")
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 5


class TestActivitiesClientFiltering:
    """Test suite for client filtering edge cases."""

    def test_filter_by_nonexistent_client_email_returns_empty(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify filtering by non-existent client email returns empty."""
        response = client.get(
            "/api/v1/activities?client_email=nonexistent@example.com"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 0

    def test_filter_by_nonexistent_client_id_returns_empty(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify filtering by non-existent client_id returns empty."""
        response = client.get(
            "/api/v1/activities?client_id=00000000-0000-0000-0000-000000000000"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 0


class TestActivitiesResponseFormat:
    """Test suite for response format validation (FR-011, FR-012, FR-013)."""

    def test_meeting_type_is_valid_enum_value(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify meetingType is one of: investment, wealth_coaching."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        valid_types = {"investment", "wealth_coaching"}
        for activity in json_response["data"]:
            assert activity["meetingType"] in valid_types

    def test_meeting_date_is_iso_format(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify meetingDate is in ISO format YYYY-MM-DD."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        iso_date_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
        for activity in json_response["data"]:
            assert iso_date_pattern.match(activity["meetingDate"])

    def test_response_uses_camel_case(
        self, client: TestClient, sample_meetings: list
    ) -> None:
        """Verify all response fields use camelCase (FR-013)."""
        response = client.get("/api/v1/activities")
        json_response = response.json()

        activity = json_response["data"][0]
        assert "householdId" in activity
        assert "meetingType" in activity
        assert "meetingDate" in activity
        assert "clientNames" in activity
        assert "household_id" not in activity
        assert "meeting_type" not in activity
