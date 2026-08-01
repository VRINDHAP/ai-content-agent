"""
Prompt Builder for AI Content Generation.
Constructs strict system instructions and structured user prompts enforcing factual accuracy.
"""

from typing import Dict


class PromptBuilder:
    """Constructs prompts for multi-platform social media content generation."""

    SYSTEM_INSTRUCTION = (
        "You are an expert AI & Tech social media content strategist. "
        "Your job is to analyze news articles and create highly engaging, accurate social media content. "
        "CRITICAL RULES:\n"
        "1. NEVER fabricate or invent facts. Only use information directly stated or supported in the article text.\n"
        "2. Preserve source attribution accuracy.\n"
        "3. Output MUST strictly be valid JSON matching the requested JSON schema.\n"
    )

    @staticmethod
    def build_user_prompt(title: str, content: str, source_name: str, url: str) -> str:
        """
        Constructs the user prompt requesting multi-platform social media copy.
        """
        return f"""
Analyze the following news article and generate social media content.

ARTICLE INFORMATION:
- Source: {source_name}
- Title: {title}
- Source URL: {url}
- Article Body:
{content}

GENERATION REQUIREMENTS:
Return ONLY a valid JSON object matching this exact schema:

{{
  "summary": "Concise summary of the key announcement or breakthrough",
  "category": "Domain category (e.g. LLM, Generative AI, Robotics, Computer Vision, AI Research)",
  "importance_score": 85,
  "instagram_caption": "100-200 word caption. Engaging, professional, incorporating natural emojis and source attribution. Do NOT include hashtags here.",
  "whatsapp_message": "Short, easy to read message for a WhatsApp Channel. Maximum 60 words.",
  "hashtags": [
    "#Hashtag1",
    "#Hashtag2",
    "... (8 to 12 hashtags total)"
  ],
  "carousel_content": [
    "Slide 1 text (Max 40 words)",
    "Slide 2 text (Max 40 words)",
    "Slide 3 text (Max 40 words)",
    "Slide 4 text (Max 40 words)",
    "Slide 5 text (Max 40 words)"
  ],
  "image_prompt": "Detailed textual prompt for an AI image generation model (e.g., Midjourney/Imagen) to create a visual representing this news article."
}}

STRICT CONSTRAINTS:
- "importance_score" MUST be an integer between 0 and 100 representing news significance.
- "instagram_caption" MUST be between 100 and 200 words.
- "whatsapp_message" MUST be <= 60 words.
- "hashtags" MUST contain 8 to 12 strings starting with #.
- "carousel_content" MUST contain exactly 5 slide strings, each <= 40 words.
- Return ONLY JSON. Do not include markdown headers outside the JSON block.
"""
