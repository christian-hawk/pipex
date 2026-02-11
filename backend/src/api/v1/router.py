from fastapi import APIRouter

from src.api.v1.endpoints import activities, admin, compass, crm, health, households, calculations, compass_generate, topics, auth, team_members, sync
from src.api.v1 import compass_local, compass_stepfunctions

router = APIRouter(prefix="/api/v1")

router.include_router(health.router, tags=["health"])
router.include_router(auth.router, tags=["auth"])
router.include_router(admin.router, prefix="/admin", tags=["admin"])
router.include_router(crm.router, tags=["crm"])
router.include_router(activities.router, tags=["activities"])
router.include_router(households.router, tags=["households"])
router.include_router(calculations.router, tags=["calculations"])
router.include_router(compass_generate.router, tags=["compass-generation"])
router.include_router(topics.router, tags=["topics"])
# Include compass endpoints
router.include_router(compass.router, tags=["compass"])
router.include_router(compass_local.router, tags=["compass-local"])
router.include_router(compass_stepfunctions.router, tags=["compass-pipeline"])
router.include_router(sync.router, tags=["sync"])
router.include_router(team_members.router, tags=["lookup"])
