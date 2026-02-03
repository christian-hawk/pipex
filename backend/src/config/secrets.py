from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import json
import os

import boto3
from botocore.exceptions import BotoCoreError, ClientError


class SecretSettings(BaseModel):
    database_url: str
    database_username: str
    database_password: str
    apigw_api_key: str


class LocalSecretSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.secrets",
        extra="ignore",
    )

    database_url: str
    database_username: str
    database_password: str
    apigw_api_key: str


SECRETS_MANAGER_ARN = os.getenv(
    "SECRETS_MANAGER_ARN",
    "arn:aws:secretsmanager:us-east-1:752995910791:secret:dev-evexia-secret-manager-ixEUNJ", # TODO: review keeping hardcoded account
)


def _region_from_arn(arn: str) -> str | None:
    parts = arn.split(":")
    return parts[3] or None if len(parts) >= 4 else None


@lru_cache
def _load_secret_payload() -> dict[str, str]:
    """Fetch and cache the full JSON payload from AWS Secrets Manager."""
    if not SECRETS_MANAGER_ARN:
        raise RuntimeError("SECRETS_MANAGER_ARN is not set")

    region = _region_from_arn(SECRETS_MANAGER_ARN)
    client = (
        boto3.client("secretsmanager", region_name=region)
        if region
        else boto3.client("secretsmanager")
    )

    try:
        response = client.get_secret_value(SecretId=SECRETS_MANAGER_ARN)
    except (BotoCoreError, ClientError) as exc:
        raise RuntimeError(
            f"Failed to load secret '{SECRETS_MANAGER_ARN}': {exc}"
        ) from exc

    secret_str = response.get("SecretString")
    if not secret_str:
        raise RuntimeError(f"Empty SecretString for '{SECRETS_MANAGER_ARN}'")

    return json.loads(secret_str)


def _get_secret_value(env_var_name: str) -> str:
    """Resolve a secret value from AWS Secrets Manager.

    The env var holds the KEY name inside the Secrets Manager JSON payload,
    not the secret value itself.
    Example: DATABASE_URL="db_connection_string"
    → looks up payload["db_connection_string"] in AWS.
    """
    key = os.getenv(env_var_name)
    if not key:
        raise ValueError(f"Env var '{env_var_name}' is not set")

    payload = _load_secret_payload()
    value = payload.get(key)
    if value is None:
        raise KeyError(f"Key '{key}' not found in secret payload")
    return value


def _load_from_aws() -> SecretSettings:
    return SecretSettings(
        database_url=_get_secret_value("DATABASE_URL"),
        database_username=_get_secret_value("DATABASE_USERNAME"),
        database_password=_get_secret_value("DATABASE_PASSWORD"),
        api_gw_api_key=_get_secret_value("APIGW_API_KEY"),
    )


def load_secrets(env: str) -> SecretSettings:
    if env == "local":
        local = LocalSecretSettings()
        return SecretSettings(**local.model_dump())
    return _load_from_aws()
