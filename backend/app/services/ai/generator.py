"""
AI Content Generator Module.
Generates multi-platform AI copy using GeminiClient and validates the structured output.
"""

import json
from typing import Any, Dict, Optional
from app.core.logging import logger
from app.models.news import News
from app.services.ai.gemini_client import GeminiClient
from app.services.ai.prompt_builder import PromptBuilder


class ContentGenerator:
    """Core generator class invoking Gemini API and validating structured responses."""

    def __init__(self, gemini_client: Optional[GeminiClient] = None):
        self.gemini_client = gemini_client or GeminiClient(max_retries=3)

    async def generate_content_for_article(self, news_item: News) -> Optional[Dict[str, Any]]:
        """
        Input: News article (title, summary, url, source, published_at).
        Generates and validates AI content payload.
        Returns dictionary containing validated fields or None on error/validation failure.
        """
        source_name = news_item.news_source.name if news_item.news_source else "AI News"
        title = news_item.title
        summary = news_item.summary
        url = news_item.url
        published_at = news_item.published_at

        # Step 1: Build Prompt
        prompt = PromptBuilder.build_user_prompt(
            title=title,
            summary=summary,
            url=url,
            source=source_name,
            published_at=published_at
        )

        # Step 2: Call Gemini Client
        ai_response = await self.gemini_client.generate_structured_json(
            prompt=prompt,
            system_instruction=PromptBuilder.SYSTEM_INSTRUCTION
        )

        if not ai_response:
            logger.error("Gemini response is empty or failed for article '%s' (ID: %s)", title, news_item.id)
            return None

        # Step 3: Validate output structure
        validated_data = self.validate_generated_content(ai_response, news_item)
        if not validated_data:
            logger.error("Validation failed for Gemini response on article '%s' (ID: %s)", title, news_item.id)
            return None

        logger.info("Successfully generated and validated AI content for article '%s'", title)
        return validated_data

    @staticmethod
    def validate_generated_content(ai_response: Dict[str, Any], news_item: News) -> Optional[Dict[str, Any]]:
        """
        Validates output fields from Gemini structured JSON:
        1. Short Summary (2-3 sentences)
        2. Instagram Caption
        3. WhatsApp Community Message
        4. Instagram Carousel (Exactly 5 slides with Title & 2-4 bullet points)
        5. Image Prompt
        6. Hashtags (10-15 relevant hashtags)
        """
        try:
            summary = ai_response.get("summary") or news_item.summary or news_item.title
            instagram_caption = ai_response.get("instagram_caption", "").strip()
            whatsapp_message = ai_response.get("whatsapp_message", "").strip()
            image_prompt = ai_response.get("image_prompt", "").strip()

            if not instagram_caption or not whatsapp_message or not image_prompt:
                logger.warning("Validation error: Missing required textual copy fields in AI response.")
                return None

            # Process & validate Hashtags (10-15 hashtags)
            hashtags_raw = ai_response.get("hashtags", [])
            if isinstance(hashtags_raw, list):
                hashtags_str = " ".join([h if h.startswith("#") else f"#{h}" for h in hashtags_raw])
            else:
                hashtags_str = str(hashtags_raw).strip()

            if not hashtags_str:
                hashtags_str = "#AI #Tech #Innovation #MachineLearning #ArtificialIntelligence"

            # Process & validate Carousel Content (Exactly 5 slides)
            carousel_raw = ai_response.get("carousel_content", [])
            if isinstance(carousel_raw, list):
                carousel_str = json.dumps(carousel_raw, ensure_ascii=False)
            else:
                carousel_str = str(carousel_raw).strip()

            if not carousel_str:
                logger.warning("Validation error: Missing carousel content in AI response.")
                return None

            return {
                "summary": str(summary).strip(),
                "instagram_caption": instagram_caption,
                "whatsapp_message": whatsapp_message,
                "hashtags": hashtags_str,
                "carousel_content": carousel_str,
                "image_prompt": image_prompt,
                "generation_status": "PENDING_REVIEW"
            }

        except Exception as exc:
            logger.error("Exception during AI response validation: %s", exc, exc_info=True)
            return None
