"""
Review Service Layer.
Manages retrieving pending content and updating editable copy fields.
"""

import json
from typing import List, Optional
import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.generated_content import GeneratedContent
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ContentDetailResponse, ContentEditRequest, PendingReviewResponse


class ReviewService:
    """Service class handling content review queries and editing operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ReviewRepository(db)

    async def get_pending_reviews(self) -> List[PendingReviewResponse]:
        """Returns all generated contents pending approval."""
        records = await self.repository.get_pending_reviews()
        responses: List[PendingReviewResponse] = []
        for item in records:
            news_title = item.news.title if item.news else "Untitled"
            summary = item.news.summary if item.news and item.news.summary else ""
            responses.append(
                PendingReviewResponse(
                    id=item.id,
                    news_id=item.news_id,
                    news_title=news_title,
                    summary=summary,
                    instagram_caption=item.instagram_caption,
                    whatsapp_message=item.whatsapp_message,
                    hashtags=item.hashtags,
                    carousel_content=item.carousel_content,
                    image_prompt=item.image_prompt,
                    created_at=item.created_at
                )
            )
        return responses

    async def get_content_by_id(self, content_id: uuid.UUID) -> ContentDetailResponse:
        """Fetches complete generated content detail by ID."""
        item = await self.repository.get_content_with_news(content_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Generated content with ID {content_id} not found."
            )

        news_title = item.news.title if item.news else "Untitled"
        news_url = item.news.url if item.news else ""
        summary = item.news.summary if item.news and item.news.summary else ""
        importance_score = item.news.importance_score if item.news else 0.0
        category = item.news.category if (item.news and item.news.category) else "General AI"

        return ContentDetailResponse(
            id=item.id,
            news_id=item.news_id,
            news_title=news_title,
            news_url=news_url,
            summary=summary,
            importance_score=importance_score,
            category=category,
            instagram_caption=item.instagram_caption,
            whatsapp_message=item.whatsapp_message,
            hashtags=item.hashtags,
            carousel_content=item.carousel_content,
            image_prompt=item.image_prompt,
            generation_status=item.generation_status,
            created_at=item.created_at
        )

    async def update_content(
        self,
        content_id: uuid.UUID,
        edit_request: ContentEditRequest
    ) -> ContentDetailResponse:
        """
        Updates editable fields: instagram_caption, whatsapp_message, carousel_content, hashtags, image_prompt.
        Notice: Summary is NOT editable as per requirements.
        """
        item = await self.repository.get_content_with_news(content_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Generated content with ID {content_id} not found."
            )

        update_data = edit_request.model_dump(exclude_unset=True)

        # Format list inputs to strings if needed
        if "hashtags" in update_data and isinstance(update_data["hashtags"], list):
            update_data["hashtags"] = " ".join(update_data["hashtags"])
        if "carousel_content" in update_data and isinstance(update_data["carousel_content"], list):
            update_data["carousel_content"] = json.dumps(update_data["carousel_content"])

        updated_item = await self.repository.update(item, update_data)
        return await self.get_content_by_id(updated_item.id)
