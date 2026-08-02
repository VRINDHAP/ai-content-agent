"""
Approval Pydantic Schemas.
"""

from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict
from app.models.approval import ApprovalStatus


class ApprovalBase(BaseModel):
    generated_content_id: uuid.UUID
    approved_by: Optional[uuid.UUID] = None
    status: ApprovalStatus = ApprovalStatus.PENDING
    comment: Optional[str] = None


class ApprovalCreate(ApprovalBase):
    pass


class ApprovalUpdate(BaseModel):
    status: Optional[ApprovalStatus] = None
    comment: Optional[str] = None


class ApprovalResponse(ApprovalBase):
    id: uuid.UUID
    approved_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
