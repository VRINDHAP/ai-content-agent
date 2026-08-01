"""
AI Content Generator Service.
Connects GeminiClient, PromptBuilder, and database operations to generate social media copy and update News status.
"""

import json
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import logger
from app.models.generated_content import GeneratedContent
from app.models.news import News, NewsStatus
from app.services.ai.gemini_client import GeminiClient
from app.services.ai.prompt_builder import PromptBuilder


class ContentGenerator:
    """Service generating social media content for a single News article."""

    def __init__(self, db: AsyncSession, gemini_client: Optional[GeminiClient] = None):
        self.db = db
        self.gemini_client = gemini_client or GeminiClient(max_retries=3)

    async def process_news_item(self, news_item: News) -> bool:
        """
        Generates multi-platform social media copy for a news article.
        Saves result to generated_contents table and updates News status to GENERATED.
        Returns True if successful, False otherwise.
        """
        article_title = news_item.title
        article_content = news_item.content or news_item.summary or news_item.title
        source_name = news_item.news_source.name if news_item.news_source else "AI News"
        article_url = news_item.url

        logger.info("Generating AI content for article '%s' (ID: %s)", article_title, news_item.id)

        prompt = PromptBuilder.build_user_prompt(
            title=article_title,
            content=article_content,
            source_name=source_name,
            url=article_url
        )

        ai_response = await self.gemini_client.generate_structured_json(
            prompt=prompt,
            system_instruction=PromptBuilder.SYSTEM_INSTRUCTION
        )

        if not ai_response:
            logger.error(
                "Failed to generate content for article '%s' (ID: %s). News status remains NEW.",
                article_title,
                news_item.id
            )
            return False

        try:
            # Extract generated attributes
            summary = ai_response.get("summary", news_item.summary or article_title)
            category = ai_response.get("category", "AI/Tech")
            importance_score = float(ai_response.get("importance_score", 50.0))
            instagram_caption = ai_response.get("instagram_caption", "")
            whatsapp_message = ai_response.get("whatsapp_message", "")
            
            hashtags_raw = ai_response.get("hashtags", [])
            hashtags = " ".join(hashtags_raw) if isinstance(hashtags_raw, list) else str(hashtags_raw)

            carousel_raw = ai_response.get("carousel_content", [])
            carousel_content = json.dumps(carousel_raw) if isinstance(carousel_raw, list) else str(carousel_raw)

            image_prompt = ai_response.get("image_prompt", "")

            # Create GeneratedContent record
            generated_record = GeneratedContent(
                news_id=news_item.id,
                instagram_caption=instagram_caption,
                whatsapp_message=whatsapp_message,
                hashtags=hashtags,
                image_prompt=image_prompt,
                carousel_content=carousel_content,
                generation_status="GENERATED"
            )

            self.db.add(generated_record)

            # Update News article status and metadata
            news_item.status = NewsStatus.GENERATED
            news_item.summary = summary
            news_item.category = category
            news_item.importance_score = importance_score

            await self.db.commit()
            logger.info("Successfully saved generated_contents and updated News status to GENERATED for ID %s", news_item.id)
            return True

        except Exception as exc:
            await self.db.rollback()
            logger.error(
                "Database error while saving generated content for article ID %s: %s",
                news_item.id,
                exc,
                exc_info=True
            )
            return False
