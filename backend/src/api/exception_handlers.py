"""Global exception handlers for consistent error response formatting.

All error responses follow the ErrorResponse schema:
    {"error": "<HTTP phrase>", "message": "<detail>", "statusCode": <code>}
"""

from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.schemas.common import ErrorResponse


def _build_error_response(status_code: int, message: str) -> JSONResponse:
    """Build a JSONResponse using the ErrorResponse schema as source of truth."""
    error_body = ErrorResponse(
        error=HTTPStatus(status_code).phrase,
        message=message,
        status_code=status_code,
    )
    return JSONResponse(
        status_code=status_code,
        content=error_body.model_dump(by_alias=True),
    )


async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Convert any HTTPException into the standard ErrorResponse format."""
    detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    return _build_error_response(exc.status_code, detail)


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Convert Pydantic RequestValidationError into ErrorResponse format."""
    errors = exc.errors()
    messages = [
        f"{' -> '.join(str(loc) for loc in err['loc'])}: {err['msg']}"
        for err in errors
    ]
    combined_message = "; ".join(messages)
    return _build_error_response(422, combined_message)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all global exception handlers on the FastAPI application."""
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
