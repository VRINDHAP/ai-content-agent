"""
Approval Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict
from app.models.approval import ApprovalAction


class ApprovalBase(BaseModel):
    content_id: uuid.UUID
    user_id: Optional[uuid.UUID] = None
    action: ApprovalAction = ApprovalAction.PENDING
    comments: Optional[str] = None
    edited_content: Optional[str] = None


class ApprovalCreate(ApprovalBase):
    pass


class ApprovalUpdate(BaseModel):
    action: Optional[ApprovalAction] = None
    comments: Optional[str] = None
    edited_content: Optional[str] = None


class ApprovalResponse(ApprovalBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
