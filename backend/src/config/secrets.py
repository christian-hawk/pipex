"""Configuration for secrets management.

This module loads secrets from environment variables for use in both
local development and GCP Cloud Run deployment.
"""

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class SecretSettings(BaseModel):
    """Secret settings loaded from environment variables."""

    database_url: str
    database_username: str = ""
    database_password: str = ""
    apigw_api_key: str = ""
    jwt_secret_key: str = "change-me-in-production"


class EnvSecretSettings(BaseSettings):
    """Load secrets from environment variables or .env files."""

    model_config = SettingsConfigDict(
        env_file=".env.secrets",
        extra="ignore",
    )

    database_url: str = "postgresql://user:apppwd@localhost:5432/evexia"
    database_username: str = "user"
    database_password: str = "apppwd"
    apigw_api_key: str = "local-dev-api-key"
    jwt_secret_key: str = "local-dev-jwt-secret-key"


def load_secrets(env: str) -> SecretSettings:
    """Load secrets from environment variables.

    Args:
        env: Environment name (local, development, production)

    Returns:
        SecretSettings instance with loaded secrets

    Note:
        For GCP Cloud Run, secrets are passed as environment variables.
        For local development, they can be set in .env.secrets file.
    """
    settings = EnvSecretSettings()
    return SecretSettings(**settings.model_dump())
