"""FastAPI application entry point.

This module creates and configures the FastAPI application instance,
including middleware, routers, and startup configuration.
"""

import logging
import os
import uuid
from contextlib import asynccontextmanager

import bcrypt
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from src.api.exception_handlers import register_exception_handlers
from src.api.v1.router import router as v1_router
from src.config import app_settings
from src.db.base import Base
from src.db.session import engine, SessionLocal

logger = logging.getLogger(__name__)

API_TITLE = "Evexia Compass API"
API_VERSION = "0.1.0"
API_DESCRIPTION = "Backend API for Evexia Compass health platform"

SCHEMAS = ["external_data", "compass", "app", "auth"]


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Create database schemas, tables, and seed admin user on startup."""
    import src.db.models  # noqa: F401 — ensure all models are registered with Base.metadata
    from src.db.models.auth.users import User

    with engine.connect() as conn:
        for schema in SCHEMAS:
            conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema}"))
        conn.commit()
    Base.metadata.create_all(bind=engine)
    logger.info("Database schemas and tables initialized")

    # Seed default admin user if not present
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@evexia.com").first()
        if not admin:
            default_password = os.getenv("ADMIN_DEFAULT_PASSWORD", "admin123")
            hashed = bcrypt.hashpw(default_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            admin = User(
                user_id=uuid.uuid4(),
                email="admin@evexia.com",
                password_hash=hashed,
                display_name="Admin User",
                role="admin",
            )
            db.add(admin)
            db.commit()
            logger.info("Seeded default admin user (admin@evexia.com)")
    finally:
        db.close()

    yield


app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION,
    lifespan=lifespan,
)

# Configure CORS to allow frontend access
default_origins = [
    "http://localhost:4200",
    "http://127.0.0.1:4200",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]

# Use configured origins or default to local development
use_wildcard = False
if app_settings.cors_origins:
    if app_settings.cors_origins == "*":
        # For Cloud Run deployment, use regex pattern instead of wildcard
        # This allows credentials while being permissive for demo/dev
        cors_origins = default_origins
        use_wildcard = True
    else:
        cors_origins = app_settings.cors_origins.split(",")
else:
    cors_origins = default_origins

# Add regex pattern for Cloud Run URLs (always enabled for production deployments)
import re
cors_origin_regex = r"https://.*\.run\.app$"

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_origin_regex=cors_origin_regex,  # Always allow Cloud Run URLs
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
