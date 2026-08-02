"""
News Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict
from app.models.news import NewsStatus


class NewsBase(BaseModel):
    news_source_id: uuid.UUID
    title: str
    url: str
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    category: Optional[str] = None
    importance_score: float = 0.0
    status: NewsStatus = NewsStatus.NEW


class NewsCreate(NewsBase):
    pass


class NewsUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    category: Optional[str] = None
    importance_score: Optional[float] = None
    status: Optional[NewsStatus] = None


class NewsResponse(NewsBase):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
