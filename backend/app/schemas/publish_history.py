"""
PublishHistory Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict
from app.models.publish_history import PublishPlatform


class PublishHistoryBase(BaseModel):
    generated_content_id: uuid.UUID
    platform: PublishPlatform
    published_by: Optional[uuid.UUID] = None
    post_url: Optional[str] = None
    status: str = "SUCCESS"


class PublishHistoryCreate(PublishHistoryBase):
    pass


class PublishHistoryResponse(PublishHistoryBase):
    id: uuid.UUID
    published_at: datetime

    model_config = ConfigDict(from_attributes=True)
