"""
GeneratedContent Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict


class GeneratedContentBase(BaseModel):
    news_id: uuid.UUID
    instagram_caption: str
    whatsapp_message: str
    hashtags: str
    image_prompt: str
    carousel_content: str
    generation_status: str = "PENDING"


class GeneratedContentCreate(GeneratedContentBase):
    pass


class GeneratedContentUpdate(BaseModel):
    instagram_caption: Optional[str] = None
    whatsapp_message: Optional[str] = None
    hashtags: Optional[str] = None
    image_prompt: Optional[str] = None
    carousel_content: Optional[str] = None
    generation_status: Optional[str] = None


class GeneratedContentResponse(GeneratedContentBase):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
