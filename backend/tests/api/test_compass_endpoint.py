"""API tests for POST /compass endpoint."""

from uuid import uuid4

import pytest


class TestCompassEndpointErrors:

    def test_invalid_uuid_returns_422(self, client) -> None:
        response = client.post("/api/v1/compass", json={"activityId": "not-a-uuid"})
        assert response.status_code == 422

    def test_nonexistent_activity_returns_404(self, client) -> None:
        nonexistent_id = str(uuid4())
        response = client.post("/api/v1/compass", json={"activityId": nonexistent_id})
        assert response.status_code == 404
