from fastapi import APIRouter

from src.api.v1.endpoints import activities, health

router = APIRouter(prefix="/api/v1")

router.include_router(health.router, tags=["health"])
router.include_router(activities.router, tags=["activities"])
