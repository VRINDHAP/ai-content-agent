"""
NewsSource Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict


class NewsSourceBase(BaseModel):
    name: str
    base_url: str
    rss_url: Optional[str] = None
    source_type: str = "RSS"
    is_active: bool = True


class NewsSourceCreate(NewsSourceBase):
    pass


class NewsSourceUpdate(BaseModel):
    name: Optional[str] = None
    base_url: Optional[str] = None
    rss_url: Optional[str] = None
    source_type: Optional[str] = None
    is_active: Optional[bool] = None


class NewsSourceResponse(NewsSourceBase):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
