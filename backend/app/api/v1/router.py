"""
API v1 Router Aggregator.
Combines health and review routers into the versioned API router tree.
"""

from fastapi import APIRouter
from app.api.v1.endpoints import health, review

api_v1_router = APIRouter()

# Include endpoint sub-routers
api_v1_router.include_router(health.router, tags=["Health"])
api_v1_router.include_router(review.router, tags=["Review & Approval Workflow"])
