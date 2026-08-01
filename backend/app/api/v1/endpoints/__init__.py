"""
API Endpoints Package Initialization.
Exposes health and review sub-routers.
"""
from app.api.v1.endpoints import health, review

__all__ = ["health", "review"]
