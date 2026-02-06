from fastapi import APIRouter

from src.api.v1.endpoints import activities, compass, health, households, team_members

router = APIRouter(prefix="/api/v1")

router.include_router(health.router, tags=["health"])
router.include_router(activities.router, tags=["activities"])
router.include_router(households.router, tags=["households"])
router.include_router(compass.router, tags=["compass"])
router.include_router(team_members.router, tags=["lookup"])
