"""
PublishHistory Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict
from app.models.publish_history import PublishStatus, TargetPlatform


class PublishHistoryBase(BaseModel):
    content_id: uuid.UUID
    platform: TargetPlatform
    status: PublishStatus
    platform_post_id: Optional[str] = None
    error_message: Optional[str] = None


class PublishHistoryCreate(PublishHistoryBase):
    pass


class PublishHistoryResponse(PublishHistoryBase):
    id: uuid.UUID
    published_at: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
