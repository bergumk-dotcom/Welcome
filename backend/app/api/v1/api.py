"""
API v1 router aggregation
"""

from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    insights,
    partners,
    investments,
    risks,
    config,
    collection,
    admin,
    notifications,
    preferences,
    data_sources
)

api_router = APIRouter()

# Include authentication endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])

# Include Phase Two endpoints
api_router.include_router(
    insights.router,
    prefix="/insights",
    tags=["market-insights"]
)

api_router.include_router(
    partners.router,
    prefix="/partners",
    tags=["partner-management"]
)

api_router.include_router(
    investments.router,
    prefix="/investments",
    tags=["ai-investments"]
)

api_router.include_router(
    risks.router,
    prefix="/risks",
    tags=["risk-management"]
)

api_router.include_router(
    config.router,
    prefix="/config",
    tags=["configuration"]
)

api_router.include_router(
    collection.router,
    prefix="/collection",
    tags=["data-collection"]
)

# Include admin endpoints (Phase Three - RBAC)
api_router.include_router(
    admin.router,
    prefix="/admin",
    tags=["administration"]
)

# Include notification endpoints (Phase Three - Sprint 4)
api_router.include_router(
    notifications.router,
    prefix="/notifications",
    tags=["notifications"]
)

api_router.include_router(
    preferences.router,
    prefix="/preferences",
    tags=["user-preferences"]
)

# Include data sources endpoints (Phase Three - Sprint 2)
api_router.include_router(
    data_sources.router,
    prefix="/data-sources",
    tags=["data-sources"]
)