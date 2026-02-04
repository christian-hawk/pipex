import json
import os
from functools import lru_cache

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv

load_dotenv()

SECRETS_MANAGER_ARN = os.getenv(
    "SECRETS_MANAGER_ARN",
    "arn:aws:secretsmanager:us-east-1:752995910791:secret:dev-evexia-secret-manager-ixEUNJ",
)


def _secret_region_from_arn(arn: str) -> str | None:
    parts = arn.split(":")
    if len(parts) >= 4:
        return parts[3] or None
    return None


@lru_cache
def _load_secret_payload() -> dict[str, str]:
    if not SECRETS_MANAGER_ARN:
        return {}

    region = _secret_region_from_arn(SECRETS_MANAGER_ARN)
    client = (
        boto3.client("secretsmanager", region_name=region)
        if region
        else boto3.client("secretsmanager")
    )
    try:
        response = client.get_secret_value(SecretId=SECRETS_MANAGER_ARN)
    except (BotoCoreError, ClientError):
        return {}

    secret_str = response.get("SecretString")
    if not secret_str:
        return {}
    try:
        return json.loads(secret_str)
    except json.JSONDecodeError:
        return {}


def _get_secret_value(env_var_name: str) -> str:
    key = os.getenv(env_var_name)
    if not key:
        return ""
    return _load_secret_payload().get(key, "")


class Settings:
    DATABASE_URL: str = _get_secret_value("DATABASE_URL_SECRET_KEY")
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "")
    DATABASE_USERNAME: str = _get_secret_value("DATABASE_USERNAME_SECRET_KEY")
    DATABASE_PASSWORD: str = _get_secret_value("DATABASE_PASSWORD_SECRET_KEY")
    APIGW_API_KEY: str = _get_secret_value("APIGW_API_KEY_SECRET_KEY")


settings = Settings()
