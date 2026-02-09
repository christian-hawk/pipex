"""Unit tests for exception handler functions."""

import json
from unittest.mock import MagicMock

import pytest
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.api.exception_handlers import (
    _build_error_response,
    http_exception_handler,
    validation_exception_handler,
)


class TestBuildErrorResponse:

    def test_produces_correct_structure(self) -> None:
        response = _build_error_response(404, "Resource not found")
        body = json.loads(response.body)

        assert response.status_code == 404
        assert body == {
            "error": "Not Found",
            "message": "Resource not found",
            "statusCode": 404,
        }

    def test_conflict_uses_correct_phrase(self) -> None:
        response = _build_error_response(409, "Already exists")
        body = json.loads(response.body)

        assert body["error"] == "Conflict"

    def test_unprocessable_content_phrase(self) -> None:
        response = _build_error_response(422, "Invalid input")
        body = json.loads(response.body)

        assert body["error"] == "Unprocessable Content"

    def test_bad_request_phrase(self) -> None:
        response = _build_error_response(400, "Bad data")
        body = json.loads(response.body)

        assert body["error"] == "Bad Request"


class TestHttpExceptionHandler:

    @pytest.mark.asyncio
    async def test_converts_http_exception_to_error_response(self) -> None:
        request = MagicMock()
        exc = StarletteHTTPException(status_code=404, detail="Not here")

        response = await http_exception_handler(request, exc)
        body = json.loads(response.body)

        assert response.status_code == 404
        assert body["message"] == "Not here"
        assert body["error"] == "Not Found"
        assert body["statusCode"] == 404

    @pytest.mark.asyncio
    async def test_handles_non_string_detail(self) -> None:
        request = MagicMock()
        exc = StarletteHTTPException(status_code=400, detail={"key": "value"})

        response = await http_exception_handler(request, exc)
        body = json.loads(response.body)

        assert response.status_code == 400
        assert isinstance(body["message"], str)


class TestValidationExceptionHandler:

    @pytest.mark.asyncio
    async def test_converts_validation_error(self) -> None:
        request = MagicMock()
        exc = RequestValidationError(
            errors=[
                {
                    "loc": ("body", "activityId"),
                    "msg": "invalid uuid",
                    "type": "value_error",
                }
            ]
        )

        response = await validation_exception_handler(request, exc)
        body = json.loads(response.body)

        assert response.status_code == 422
        assert body["error"] == "Unprocessable Content"
        assert "activityId" in body["message"]
        assert "invalid uuid" in body["message"]
        assert body["statusCode"] == 422

    @pytest.mark.asyncio
    async def test_joins_multiple_errors(self) -> None:
        request = MagicMock()
        exc = RequestValidationError(
            errors=[
                {"loc": ("body", "field_a"), "msg": "required", "type": "missing"},
                {"loc": ("body", "field_b"), "msg": "too short", "type": "value_error"},
            ]
        )

        response = await validation_exception_handler(request, exc)
        body = json.loads(response.body)

        assert "field_a" in body["message"]
        assert "field_b" in body["message"]
        assert ";" in body["message"]
