"""FastAPI application entry point.

This module creates and configures the FastAPI application instance,
including middleware, routers, and startup configuration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.exception_handlers import register_exception_handlers
from src.api.v1.router import router as v1_router
from src.config import app_settings

API_TITLE = "Evexia Compass API"
API_VERSION = "0.1.0"
API_DESCRIPTION = "Backend API for Evexia Compass health platform"

app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION,
)

# Configure CORS to allow frontend access
origins = [
    "http://localhost:4200",
    "http://127.0.0.1:4200",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# Use configured origins or default to local development
cors_origins = app_settings.cors_origins.split(",") if app_settings.cors_origins else origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(v1_router)


def main() -> None:
    """Run the application using uvicorn."""
    import uvicorn

    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
