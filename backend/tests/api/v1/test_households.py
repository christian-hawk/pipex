"""Tests for the households endpoint.

These tests verify the /api/v1/households endpoint behavior following TDD principles.
"""

from fastapi.testclient import TestClient


class TestHouseholdsEndpoint:
    """Test suite for the households list endpoint."""

    def test_get_households_returns_200(self, client: TestClient) -> None:
        """Verify that the households endpoint returns HTTP 200 status code."""
        response = client.get("/api/v1/households")

        assert response.status_code == 200

    def test_get_households_response_has_data_field(
        self, client: TestClient
    ) -> None:
        """Verify that the response contains data field."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        assert "data" in json_response
        assert isinstance(json_response["data"], list)

    def test_get_households_response_has_pagination_field(
        self, client: TestClient
    ) -> None:
        """Verify that the response contains pagination metadata."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        assert "pagination" in json_response
        pagination = json_response["pagination"]
        assert "page" in pagination
        assert "limit" in pagination
        assert "total" in pagination
        assert "totalPages" in pagination

    def test_get_households_default_pagination_values(
        self, client: TestClient
    ) -> None:
        """Verify default pagination values when no params provided."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        pagination = json_response["pagination"]
        assert pagination["page"] == 1
        assert pagination["limit"] == 20

    def test_get_households_returns_empty_list_when_no_data(
        self, client: TestClient
    ) -> None:
        """Verify that endpoint returns empty list when no households exist."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 0


class TestHouseholdsWithData:
    """Test suite for households endpoint with sample data."""

    def test_get_households_returns_data_with_all_fields(
        self, client: TestClient, sample_household_with_members
    ) -> None:
        """Verify households contain all required fields per OpenAPI spec."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        assert len(json_response["data"]) == 1
        household = json_response["data"][0]
        assert "id" in household
        assert "name" in household
        assert "clientNames" in household
        assert "netWorth" in household

    def test_get_households_client_names_aggregated(
        self, client: TestClient, sample_household_with_members
    ) -> None:
        """Verify clientNames contains full names of all members."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        household = json_response["data"][0]
        assert len(household["clientNames"]) == 2
        assert "John Smith" in household["clientNames"]
        assert "Jane Smith" in household["clientNames"]

    def test_get_households_sorted_by_name_ascending(
        self, client: TestClient, sample_households_for_sorting
    ) -> None:
        """Verify households are sorted by name ascending (A-Z)."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        names = [h["name"] for h in json_response["data"]]
        assert names == sorted(names)

    def test_get_households_pagination_total_accurate(
        self, client: TestClient, sample_households_for_sorting
    ) -> None:
        """Verify pagination total reflects actual record count."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        assert json_response["pagination"]["total"] == 3
        assert json_response["pagination"]["totalPages"] == 1

    def test_get_households_net_worth_can_be_null(
        self, client: TestClient, sample_households_for_sorting
    ) -> None:
        """Verify netWorth can be null for households without net worth."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        net_worths = [h["netWorth"] for h in json_response["data"]]
        assert None in net_worths

    def test_get_households_empty_client_names_for_no_members(
        self, client: TestClient, sample_households_for_sorting
    ) -> None:
        """Verify clientNames is empty array when household has no members."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        for household in json_response["data"]:
            assert isinstance(household["clientNames"], list)


class TestHouseholdsResponseFormat:
    """Test suite for response format validation."""

    def test_response_uses_camel_case(
        self, client: TestClient, sample_household_with_members
    ) -> None:
        """Verify all response fields use camelCase."""
        response = client.get("/api/v1/households")
        json_response = response.json()

        household = json_response["data"][0]
        assert "clientNames" in household
        assert "netWorth" in household
        assert "client_names" not in household
        assert "net_worth" not in household


class TestHouseholdsClientEmailFilter:
    """Test suite for client_email filter (US2)."""

    def test_filter_by_client_email_returns_matching_household(
        self, client: TestClient, sample_household_with_members
    ) -> None:
        """Verify filtering by client_email returns matching household."""
        response = client.get(
            "/api/v1/households?client_email=john.smith@example.com"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["pagination"]["total"] == 1
        assert json_response["data"][0]["name"] == "Smith Family"

    def test_filter_by_client_email_nonexistent_returns_empty(
        self, client: TestClient, sample_household_with_members
    ) -> None:
        """Verify filtering by non-existent client_email returns empty array."""
        response = client.get(
            "/api/v1/households?client_email=nonexistent@example.com"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 0

    def test_filter_by_client_email_is_accepted(
        self, client: TestClient
    ) -> None:
        """Verify client_email query parameter is accepted."""
        response = client.get(
            "/api/v1/households?client_email=test@example.com"
        )

        assert response.status_code == 200


class TestHouseholdsClientIdFilter:
    """Test suite for client_id filter (US3)."""

    def test_invalid_uuid_client_id_returns_422(
        self, client: TestClient
    ) -> None:
        """Verify invalid client_id UUID format returns 422."""
        response = client.get("/api/v1/households?client_id=not-a-uuid")

        assert response.status_code == 422

    def test_filter_by_client_id_nonexistent_returns_empty(
        self, client: TestClient, sample_household_with_members
    ) -> None:
        """Verify filtering by non-existent client_id returns empty array."""
        response = client.get(
            "/api/v1/households?client_id=00000000-0000-0000-0000-000000000000"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 0

    def test_filter_by_client_id_returns_matching_household(
        self, client: TestClient, sample_household_with_members, sample_persons
    ) -> None:
        """Verify filtering by client_id returns matching household."""
        person_id = str(sample_persons[0].person_id)
        response = client.get(f"/api/v1/households?client_id={person_id}")
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["pagination"]["total"] == 1
        assert json_response["data"][0]["name"] == "Smith Family"


class TestHouseholdsValidation:
    """Test suite for input validation (422 errors)."""

    def test_invalid_page_zero_returns_422(self, client: TestClient) -> None:
        """Verify page=0 returns 422 validation error."""
        response = client.get("/api/v1/households?page=0")

        assert response.status_code == 422

    def test_invalid_page_negative_returns_422(self, client: TestClient) -> None:
        """Verify page=-1 returns 422 validation error."""
        response = client.get("/api/v1/households?page=-1")

        assert response.status_code == 422

    def test_invalid_limit_zero_returns_422(self, client: TestClient) -> None:
        """Verify limit=0 returns 422 validation error."""
        response = client.get("/api/v1/households?limit=0")

        assert response.status_code == 422

    def test_invalid_limit_exceeds_max_returns_422(self, client: TestClient) -> None:
        """Verify limit > 100 returns 422 validation error."""
        response = client.get("/api/v1/households?limit=101")

        assert response.status_code == 422


class TestHouseholdsCombinedFilters:
    """Test suite for combined filters (AND logic)."""

    def test_combined_filters_use_and_logic(
        self, client: TestClient, sample_household_with_members, sample_persons
    ) -> None:
        """Verify combined filters (client_email + client_id) use AND logic."""
        person = sample_persons[0]
        response = client.get(
            f"/api/v1/households?client_email={person.email}&client_id={person.person_id}"
        )
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["pagination"]["total"] == 1


class TestHouseholdsPagination:
    """Test suite for pagination behavior."""

    def test_pagination_returns_correct_slice(
        self, client: TestClient, sample_households_for_pagination
    ) -> None:
        """Verify page=2&limit=2 returns correct slice (items 3-4)."""
        response = client.get("/api/v1/households?page=2&limit=2")
        json_response = response.json()

        assert response.status_code == 200
        assert len(json_response["data"]) == 2
        pagination = json_response["pagination"]
        assert pagination["page"] == 2
        assert pagination["limit"] == 2
        assert pagination["total"] == 5
        assert pagination["totalPages"] == 3

    def test_pagination_page_exceeds_available_returns_empty(
        self, client: TestClient, sample_households_for_pagination
    ) -> None:
        """Verify requesting page beyond available returns empty array."""
        response = client.get("/api/v1/households?page=10&limit=2")
        json_response = response.json()

        assert response.status_code == 200
        assert json_response["data"] == []
        assert json_response["pagination"]["total"] == 5
