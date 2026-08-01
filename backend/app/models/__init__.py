"""
Models package initialization exporting all SQLAlchemy 2.0 ORM entities and enums.
"""

from app.models.base import UUIDMixin
from app.models.user import User, UserRole
from app.models.news_source import NewsSource
from app.models.news import News, NewsStatus
from app.models.generated_content import GeneratedContent
from app.models.approval import Approval, ApprovalStatus
from app.models.publish_history import PublishHistory, PublishPlatform

__all__ = [
    "UUIDMixin",
    "User",
    "UserRole",
    "NewsSource",
    "News",
    "NewsStatus",
    "GeneratedContent",
    "Approval",
    "ApprovalStatus",
    "PublishHistory",
    "PublishPlatform",
]
