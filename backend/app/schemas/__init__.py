"""
Schemas package initialization.
"""

from app.schemas.user import UserBase, UserCreate, UserResponse, UserUpdate
from app.schemas.news_source import NewsSourceBase, NewsSourceCreate, NewsSourceResponse, NewsSourceUpdate
from app.schemas.news import NewsBase, NewsCreate, NewsResponse, NewsUpdate
from app.schemas.generated_content import (
    GeneratedContentBase,
    GeneratedContentCreate,
    GeneratedContentResponse,
    GeneratedContentUpdate,
)
from app.schemas.approval import ApprovalBase, ApprovalCreate, ApprovalResponse, ApprovalUpdate
from app.schemas.publish_history import PublishHistoryBase, PublishHistoryCreate, PublishHistoryResponse

__all__ = [
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "NewsSourceBase",
    "NewsSourceCreate",
    "NewsSourceUpdate",
    "NewsSourceResponse",
    "NewsBase",
    "NewsCreate",
    "NewsUpdate",
    "NewsResponse",
    "GeneratedContentBase",
    "GeneratedContentCreate",
    "GeneratedContentUpdate",
    "GeneratedContentResponse",
    "ApprovalBase",
    "ApprovalCreate",
    "ApprovalUpdate",
    "ApprovalResponse",
    "PublishHistoryBase",
    "PublishHistoryCreate",
    "PublishHistoryResponse",
]
