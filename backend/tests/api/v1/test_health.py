"""Tests for the health endpoint.

These tests verify the /api/v1/health endpoint behavior following TDD principles.
"""

from datetime import datetime

from fastapi.testclient import TestClient


class TestHealthEndpoint:
    """Test suite for the health check endpoint."""

    def test_health_returns_200(self, client: TestClient) -> None:
        """Verify that the health endpoint returns HTTP 200 status code."""
        response = client.get("/api/v1/health")

        assert response.status_code == 200

    def test_health_response_structure(self, client: TestClient) -> None:
        """Verify that the response contains all required fields."""
        response = client.get("/api/v1/health")
        data = response.json()

        assert "status" in data
        assert "version" in data
        assert "timestamp" in data

    def test_health_status_is_healthy(self, client: TestClient) -> None:
        """Verify that the status field returns 'healthy'."""
        response = client.get("/api/v1/health")
        data = response.json()

        assert data["status"] == "healthy"

    def test_health_timestamp_is_valid_iso_format(self, client: TestClient) -> None:
        """Verify that the timestamp is a valid ISO 8601 datetime string."""
        response = client.get("/api/v1/health")
        data = response.json()

        timestamp_str = data["timestamp"]
        parsed_timestamp = datetime.fromisoformat(timestamp_str)

        assert isinstance(parsed_timestamp, datetime)

    def test_health_version_is_not_empty(self, client: TestClient) -> None:
        """Verify that the version field is not empty."""
        response = client.get("/api/v1/health")
        data = response.json()

        assert data["version"]
        assert len(data["version"]) > 0
