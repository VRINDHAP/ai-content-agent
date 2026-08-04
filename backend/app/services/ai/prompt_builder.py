"""
Prompt Builder for AI Content Generation.
Constructs strict system instructions and structured user prompts for Gemini API.
"""

from datetime import datetime
from typing import Optional
from app.core.logging import logger


class PromptBuilder:
    """Constructs prompts for multi-platform AI social media content generation."""

    SYSTEM_INSTRUCTION = (
        "You are an elite AI & Technology content strategist and copywriter. "
        "Your task is to analyze the provided news article and generate structured social media copy across platforms. "
        "CRITICAL RULES:\n"
        "1. NEVER fabricate or invent facts. Only use information directly stated in the article.\n"
        "2. Output MUST strictly be a single valid JSON object.\n"
        "3. Follow all specified section constraints and formatting instructions exactly.\n"
    )

    @staticmethod
    def build_user_prompt(
        title: str,
        summary: Optional[str],
        url: str,
        source: str,
        published_at: Optional[datetime] = None
    ) -> str:
        """
        Constructs user prompt with input fields: title, summary, url, source, published_at.
        """
        pub_str = published_at.isoformat() if published_at else "Not specified"
        summary_str = summary or "No summary provided."

        prompt_text = f"""Analyze the following AI news article and generate structured social media copy.

INPUT ARTICLE:
- Source: {source}
- Title: {title}
- Source URL: {url}
- Publication Date: {pub_str}
- Article Summary:
{summary_str}

OUTPUT REQUIREMENTS:
Return ONLY a valid JSON object matching this exact schema:

{{
  "summary": "Short summary of the article in 2-3 concise sentences.",
  "instagram_caption": "Professional, engaging, and easy to read Instagram caption with subtle emojis and source attribution. Do NOT include hashtags here.",
  "whatsapp_message": "Short, exciting, and conversational message tailored for a WhatsApp community channel (under 60 words).",
  "carousel_content": [
    {{
      "slide_number": 1,
      "title": "Slide Title Here",
      "bullet_points": [
        "First key point (short & clear)",
        "Second key point",
        "Third key point"
      ]
    }},
    {{
      "slide_number": 2,
      "title": "Slide Title Here",
      "bullet_points": ["Point 1", "Point 2", "Point 3"]
    }},
    {{
      "slide_number": 3,
      "title": "Slide Title Here",
      "bullet_points": ["Point 1", "Point 2", "Point 3"]
    }},
    {{
      "slide_number": 4,
      "title": "Slide Title Here",
      "bullet_points": ["Point 1", "Point 2", "Point 3"]
    }},
    {{
      "slide_number": 5,
      "title": "Slide Title Here",
      "bullet_points": ["Point 1", "Point 2", "Point 3"]
    }}
  ],
  "image_prompt": "A detailed, cinematic textual prompt for AI image generators (e.g. Midjourney/Imagen) to create a visual representing this news item.",
  "hashtags": [
    "#ArtificialIntelligence",
    "#TechNews",
    "#AIResearch",
    "#Innovation",
    "#MachineLearning",
    "#FutureTech",
    "#AIAgent",
    "#TechUpdate",
    "#DeepLearning",
    "#GenerativeAI"
  ]
}}

STRICT CONSTRAINTS:
1. "summary": MUST be 2-3 sentences.
2. "instagram_caption": MUST be professional, engaging, and easy to read.
3. "whatsapp_message": MUST be short, exciting, and conversational.
4. "carousel_content": MUST be an array of EXACTLY 5 slide objects. Each slide object MUST contain a "title" string and "bullet_points" array containing 2 to 4 bullet points.
5. "image_prompt": MUST be a detailed descriptive prompt for AI image generation.
6. "hashtags": MUST be an array of EXACTLY 10 to 15 relevant hashtags starting with '#'.
7. Return ONLY valid JSON.
"""
        logger.info("Prompt built for article '%s' (%s)", title, source)
        return prompt_text
