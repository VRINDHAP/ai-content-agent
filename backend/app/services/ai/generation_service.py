"""
AI Generation Service Layer.
Queries pending news articles from PostgreSQL, invokes ContentGenerator,
saves records into GeneratedContent with status PENDING_REVIEW, and tracks statistics.
"""

from typing import Dict, List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import logger
from app.models.generated_content import GeneratedContent
from app.models.news import News, NewsStatus
from app.services.ai.generator import ContentGenerator


class GenerationService:
    """Service orchestrating AI content generation workflow against database records."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.generator = ContentGenerator()

    async def get_pending_news_items(self) -> List[News]:
        """
        Loads all news items from PostgreSQL that have not yet been processed by AI.
        Filters out articles that already have an associated GeneratedContent record.
        """
        # Subquery fetching news_ids that already have generated content
        subquery = select(GeneratedContent.news_id)

        statement = (
            select(News)
            .options(selectinload(News.news_source))
            .where(
                News.id.notin_(subquery),
                News.status == NewsStatus.NEW
            )
            .order_by(News.created_at.asc())
        )

        result = await self.db.execute(statement)
        pending_items = list(result.scalars().all())
        logger.info("News loaded: %d pending articles retrieved from database.", len(pending_items))
        return pending_items

    async def process_pending_articles(self) -> Dict[str, int]:
        """
        Processes pending articles sequentially.
        If Gemini fails for one article, continues processing remaining articles.
        Saves generated content with status PENDING_REVIEW and never regenerates existing content.
        Returns statistics dictionary: Processed, Generated, Skipped, Failed.
        """
        pending_items = await self.get_pending_news_items()

        processed_count = len(pending_items)
        generated_count = 0
        skipped_count = 0
        failed_count = 0

        for news_item in pending_items:
            logger.info("News loaded: Processing article '%s' (ID: %s)", news_item.title, news_item.id)

            # Double-check that content doesn't already exist
            existing_statement = select(GeneratedContent).where(GeneratedContent.news_id == news_item.id)
            existing_result = await self.db.execute(existing_statement)
            if existing_result.scalars().first() is not None:
                logger.info("Skipped: Content already exists for article ID %s", news_item.id)
                skipped_count += 1
                continue

            try:
                content_payload = await self.generator.generate_content_for_article(news_item)

                if not content_payload:
                    logger.error("Failed: AI generation or validation returned None for article ID %s", news_item.id)
                    failed_count += 1
                    continue

                # Create GeneratedContent record with status PENDING_REVIEW
                generated_record = GeneratedContent(
                    news_id=news_item.id,
                    instagram_caption=content_payload["instagram_caption"],
                    whatsapp_message=content_payload["whatsapp_message"],
                    hashtags=content_payload["hashtags"],
                    image_prompt=content_payload["image_prompt"],
                    carousel_content=content_payload["carousel_content"],
                    generation_status="PENDING_REVIEW"
                )

                self.db.add(generated_record)

                # Update News record summary and status
                news_item.summary = content_payload["summary"]
                news_item.status = NewsStatus.GENERATED

                await self.db.commit()
                generated_count += 1
                logger.info("Saved to database: Successfully created GeneratedContent record for article ID %s", news_item.id)

            except Exception as exc:
                await self.db.rollback()
                failed_count += 1
                logger.error("Error processing article ID %s: %s. Continuing remaining articles.", news_item.id, exc, exc_info=True)

        stats = {
            "processed": processed_count,
            "generated": generated_count,
            "skipped": skipped_count,
            "failed": failed_count
        }

        logger.info(
            "Statistics: Processed=%d, Generated=%d, Skipped=%d, Failed=%d",
            stats["processed"],
            stats["generated"],
            stats["skipped"],
            stats["failed"]
        )

        return stats
