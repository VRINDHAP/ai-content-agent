"""
Google Gemini API Async Client Wrapper.
Uses google-genai SDK with model gemini-flash-latest.
Implements 3 retries with exponential backoff and error logging.
"""

import asyncio
import json
from typing import Any, Dict, Optional
from google import genai
from google.genai import types
from app.core.config import settings
from app.core.logging import logger

MODEL_NAME = "gemini-flash-latest"


class GeminiClient:
    """Async Gemini API client wrapper for structured content generation."""

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self.api_key = settings.GEMINI_API_KEY
        if not self.api_key:
            logger.warning("GEMINI_API_KEY environment variable is not configured.")
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None

    async def generate_structured_json(
        self,
        prompt: str,
        system_instruction: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Sends generation request to Gemini model gemini-2.5-flash expecting JSON output.
        Retries up to self.max_retries (3 times) if errors occur.
        """
        if not self.client:
            logger.error("Cannot call Gemini API: GEMINI_API_KEY is missing.")
            return None

        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
            system_instruction=system_instruction
        )

        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info("Calling Gemini API (model: %s, attempt: %d/%d)...", MODEL_NAME, attempt, self.max_retries)
                
                # Execute SDK call in async thread pool executor
                loop = asyncio.get_running_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: self.client.models.generate_content(
                        model=MODEL_NAME,
                        contents=prompt,
                        config=config
                    )
                )

                if not response or not response.text:
                    raise ValueError("Received empty response payload from Gemini API.")

                # Parse JSON text
                parsed_json = json.loads(response.text.strip())
                logger.info("Successfully generated structured content from Gemini API.")
                return parsed_json

            except json.JSONDecodeError as exc:
                logger.error("Attempt %d/%d: Failed to parse Gemini response as JSON: %s", attempt, self.max_retries, exc)
            except Exception as exc:
                logger.error("Attempt %d/%d: Gemini API request failed: %s", attempt, self.max_retries, exc)

            if attempt < self.max_retries:
                backoff = 2 ** attempt
                logger.info("Retrying in %d seconds...", backoff)
                await asyncio.sleep(backoff)

        logger.error("Gemini API call failed after %d attempts.", self.max_retries)
        return None
