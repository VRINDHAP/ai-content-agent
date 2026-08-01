"""
FastAPI Router Endpoints for Review & Approval Workflow.
Provides thin HTTP routes delegating business logic to ReviewService and ApprovalService.
"""

from typing import List
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.schemas.review import (
    ApprovalRecordResponse,
    ApprovalRequest,
    ContentDetailResponse,
    ContentEditRequest,
    PendingReviewResponse,
)
from app.services.review.approval_service import ApprovalService
from app.services.review.review_service import ReviewService

router = APIRouter(prefix="/review", tags=["Review & Approval Workflow"])


@router.get("/pending", response_model=List[PendingReviewResponse], status_code=status.HTTP_200_OK)
async def get_pending_reviews(db: AsyncSession = Depends(get_db)):
    """
    Returns all generated content waiting for approval.
    Includes news title, summary, instagram caption, whatsapp message, hashtags, carousel, image prompt, and created_at.
    """
    service = ReviewService(db)
    return await service.get_pending_reviews()


@router.get("/{content_id}", response_model=ContentDetailResponse, status_code=status.HTTP_200_OK)
async def get_content_by_id(content_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """
    Returns complete generated content detail for the specified content_id.
    """
    service = ReviewService(db)
    return await service.get_content_by_id(content_id)


@router.put("/{content_id}", response_model=ContentDetailResponse, status_code=status.HTTP_200_OK)
async def update_content(
    content_id: uuid.UUID,
    request: ContentEditRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Allows editing instagram caption, whatsapp message, carousel content, hashtags, and image prompt.
    Does NOT allow editing summary.
    """
    service = ReviewService(db)
    return await service.update_content(content_id, request)


@router.post("/{content_id}/approve", response_model=ApprovalRecordResponse, status_code=status.HTTP_200_OK)
async def approve_content(
    content_id: uuid.UUID,
    request: ApprovalRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Approves generated content item.
    Updates status to APPROVED and inserts an approval audit record.
    Rejects duplicate approvals by the same user.
    """
    service = ApprovalService(db)
    return await service.approve_content(content_id, request)


@router.post("/{content_id}/reject", response_model=ApprovalRecordResponse, status_code=status.HTTP_200_OK)
async def reject_content(
    content_id: uuid.UUID,
    request: ApprovalRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Rejects generated content item.
    Updates status to REJECTED and inserts an approval audit record.
    Rejects duplicate approvals by the same user.
    """
    service = ApprovalService(db)
    return await service.reject_content(content_id, request)
