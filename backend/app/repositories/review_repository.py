"""
Review Repository Layer.
Extends BaseRepository to query pending review items, eager load news relations, and check user approvals.
"""

from typing import List, Optional
import uuid
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.approval import Approval
from app.models.generated_content import GeneratedContent
from app.models.news import News, NewsStatus
from app.repositories.base import BaseRepository


class ReviewRepository(BaseRepository[GeneratedContent]):
    """Repository handling database access for review workflow."""

    def __init__(self, session: AsyncSession):
        super().__init__(GeneratedContent, session)

    async def get_pending_reviews(self) -> List[GeneratedContent]:
        """
        Fetches all generated content records pending approval.
        Eagerly loads the associated News entity.
        """
        statement = (
            select(GeneratedContent)
            .options(selectinload(GeneratedContent.news))
            .join(News)
            .where(
                GeneratedContent.generation_status.in_(["PENDING_REVIEW", "GENERATED", "REVIEW"]),
                News.status.notin_([NewsStatus.APPROVED, NewsStatus.REJECTED, NewsStatus.PUBLISHED])
            )
            .order_by(GeneratedContent.created_at.desc())
        )
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def get_content_with_news(self, content_id: uuid.UUID) -> Optional[GeneratedContent]:
        """Fetches a single GeneratedContent record loaded with its News relation."""
        statement = (
            select(GeneratedContent)
            .options(selectinload(GeneratedContent.news))
            .where(GeneratedContent.id == content_id)
        )
        result = await self.session.execute(statement)
        return result.scalars().first()

    async def has_user_approved(self, content_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """Checks if the user has already submitted an approval/rejection record for this content item."""
        statement = select(Approval).where(
            Approval.generated_content_id == content_id,
            Approval.approved_by == user_id
        )
        result = await self.session.execute(statement)
        return result.scalars().first() is not None
