from fastapi import APIRouter

from src.schemas.common import HealthResponse

router = APIRouter()

API_VERSION = "0.1.0"


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Return the health status of the API."""
    return HealthResponse(status="healthy", version=API_VERSION)
