"""
Pydantic Schemas for Approval & Review API Endpoints.
"""

from datetime import datetime
from typing import List, Optional, Union
import uuid
from pydantic import BaseModel, ConfigDict
from app.models.approval import ApprovalStatus


class ContentEditRequest(BaseModel):
    """Request schema for editing generated social copy (summary is NOT editable)."""
    instagram_caption: Optional[str] = None
    whatsapp_message: Optional[str] = None
    carousel_content: Optional[Union[str, List[str]]] = None
    hashtags: Optional[Union[str, List[str]]] = None
    image_prompt: Optional[str] = None


class ApprovalRequest(BaseModel):
    """Request schema for approving or rejecting generated content."""
    approved_by: Optional[uuid.UUID] = None
    comment: Optional[str] = None


class PendingReviewResponse(BaseModel):
    """Response schema for items pending review list."""
    id: uuid.UUID
    news_id: uuid.UUID
    news_title: str
    summary: str
    instagram_caption: str
    whatsapp_message: str
    hashtags: str
    carousel_content: str
    image_prompt: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ContentDetailResponse(BaseModel):
    """Response schema for full generated content detail."""
    id: uuid.UUID
    news_id: uuid.UUID
    news_title: str
    news_url: str
    summary: str
    importance_score: float
    category: Optional[str] = "General AI"
    instagram_caption: str
    whatsapp_message: str
    hashtags: str
    carousel_content: str
    image_prompt: str
    generation_status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApprovalRecordResponse(BaseModel):
    """Response schema for approval/rejection audit record."""
    id: uuid.UUID
    content_id: uuid.UUID
    approved_by: Optional[uuid.UUID]
    status: ApprovalStatus
    comment: Optional[str]
    approved_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
