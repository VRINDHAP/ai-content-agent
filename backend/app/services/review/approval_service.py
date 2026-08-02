"""
Approval Service Layer.
Handles approval and rejection decisions, audit record creation, and status updates.
"""

from datetime import datetime, timezone
import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.approval import Approval, ApprovalStatus
from app.models.news import NewsStatus
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ApprovalRecordResponse, ApprovalRequest
from app.core.logging import logger


class ApprovalService:
    """Service handling approval/rejection decisions and duplicate checks."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ReviewRepository(db)

    async def approve_content(
        self,
        content_id: uuid.UUID,
        request: ApprovalRequest
    ) -> ApprovalRecordResponse:
        """
        Approves generated content item.
        Checks for duplicate approval by the same user, inserts Approval record, and updates statuses.
        """
        return await self._process_decision(content_id, request, ApprovalStatus.APPROVED)

    async def reject_content(
        self,
        content_id: uuid.UUID,
        request: ApprovalRequest
    ) -> ApprovalRecordResponse:
        """
        Rejects generated content item.
        Checks for duplicate approval by the same user, inserts Approval record, and updates statuses.
        """
        return await self._process_decision(content_id, request, ApprovalStatus.REJECTED)

    async def _process_decision(
        self,
        content_id: uuid.UUID,
        request: ApprovalRequest,
        decision_status: ApprovalStatus
    ) -> ApprovalRecordResponse:
        """Helper method processing approval or rejection decisions."""
        item = await self.repository.get_content_with_news(content_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Generated content with ID {content_id} not found."
            )

        user_id = request.approved_by

        # Validate duplicate approval by the same user
        if user_id:
            already_reviewed = await self.repository.has_user_approved(content_id, user_id)
            if already_reviewed:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"User {user_id} has already submitted an approval decision for content ID {content_id}."
                )

        now = datetime.now(timezone.utc)

        # Create Approval audit record
        approval_record = Approval(
            generated_content_id=content_id,
            approved_by=user_id,
            status=decision_status,
            comment=request.comment,
            approved_at=now
        )
        self.db.add(approval_record)

        # Update GeneratedContent and News statuses
        item.generation_status = decision_status.value
        if item.news:
            item.news.status = NewsStatus.APPROVED if decision_status == ApprovalStatus.APPROVED else NewsStatus.REJECTED

        await self.db.commit()
        await self.db.refresh(approval_record)

        logger.info(
            "Processed decision '%s' for content ID %s by user %s",
            decision_status.value,
            content_id,
            user_id
        )

        return ApprovalRecordResponse(
            id=approval_record.id,
            content_id=approval_record.generated_content_id,
            approved_by=approval_record.approved_by,
            status=approval_record.status,
            comment=approval_record.comment,
            approved_at=approval_record.approved_at
        )
