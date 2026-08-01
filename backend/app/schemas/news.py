"""
News Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict
from app.models.news import NewsStatus


class NewsBase(BaseModel):
    source_id: uuid.UUID
    title: str
    url: str
    content: Optional[str] = None
    published_at: Optional[datetime] = None
    summary: Optional[str] = None
    importance_score: float = 0.0
    category: str = "General AI"
    status: NewsStatus = NewsStatus.NEW


class NewsCreate(NewsBase):
    pass


class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    importance_score: Optional[float] = None
    category: Optional[str] = None
    status: Optional[NewsStatus] = None


class NewsResponse(NewsBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
