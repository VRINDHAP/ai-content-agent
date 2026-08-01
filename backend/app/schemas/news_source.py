"""
NewsSource Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict, HttpUrl
from app.models.news_source import SourceType


class NewsSourceBase(BaseModel):
    name: str
    url: str
    rss_url: Optional[str] = None
    source_type: SourceType = SourceType.RSS
    category: str = "AI/Tech"
    is_active: bool = True


class NewsSourceCreate(NewsSourceBase):
    pass


class NewsSourceUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[str] = None
    rss_url: Optional[str] = None
    source_type: Optional[SourceType] = None
    category: Optional[str] = None
    is_active: Optional[bool] = None


class NewsSourceResponse(NewsSourceBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
