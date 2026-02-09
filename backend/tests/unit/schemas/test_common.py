from datetime import datetime

import pytest
from pydantic import ValidationError

from src.schemas.common import ErrorResponse, HealthResponse, PaginationMeta


class TestPaginationMeta:

    def test_has_required_fields(self):
        fields = PaginationMeta.model_fields.keys()
        assert "page" in fields
        assert "limit" in fields
        assert "total" in fields
        assert "total_pages" in fields

    def test_valid_pagination_meta(self):
        meta = PaginationMeta(page=1, limit=10, total=100, total_pages=10)
        assert meta.page == 1
        assert meta.limit == 10
        assert meta.total == 100
        assert meta.total_pages == 10

    def test_page_must_be_positive(self):
        with pytest.raises(ValidationError):
            PaginationMeta(page=0, limit=10, total=100, total_pages=10)

    def test_limit_must_be_positive(self):
        with pytest.raises(ValidationError):
            PaginationMeta(page=1, limit=0, total=100, total_pages=10)

    def test_serializes_total_pages_as_camel_case(self):
        meta = PaginationMeta(page=1, limit=10, total=100, total_pages=10)
        json_data = meta.model_dump(by_alias=True)
        assert "totalPages" in json_data
        assert json_data["totalPages"] == 10


class TestErrorResponse:

    def test_has_required_fields(self):
        fields = ErrorResponse.model_fields.keys()
        assert "error" in fields
        assert "message" in fields
        assert "status_code" in fields

    def test_valid_error_response(self):
        error = ErrorResponse(error="Not Found", message="Compass not found", status_code=404)
        assert error.error == "Not Found"
        assert error.message == "Compass not found"
        assert error.status_code == 404

    def test_serializes_status_code_as_camel_case(self):
        error = ErrorResponse(error="Not Found", message="Compass not found", status_code=404)
        json_data = error.model_dump(by_alias=True)
        assert "statusCode" in json_data
        assert json_data["statusCode"] == 404

    def test_all_fields_required(self):
        with pytest.raises(ValidationError):
            ErrorResponse(error="Not Found")


class TestHealthResponse:

    def test_has_required_fields(self):
        fields = HealthResponse.model_fields.keys()
        assert "status" in fields
        assert "version" in fields
        assert "timestamp" in fields

    def test_valid_health_response(self):
        health = HealthResponse(status="healthy", version="0.1.0")
        assert health.status == "healthy"
        assert health.version == "0.1.0"
        assert isinstance(health.timestamp, datetime)

    def test_serializes_to_json(self):
        health = HealthResponse(
            status="ok",
            version="0.1.0",
            timestamp=datetime(2026, 1, 25, 12, 0, 0),
        )
        json_output = health.model_dump_json()
        assert "ok" in json_output
        assert "0.1.0" in json_output
        assert "2026-01-25" in json_output
