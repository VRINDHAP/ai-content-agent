"""
RSS Sources Configuration.
Defines the trusted list of AI news RSS feeds and configuration helper.
"""

from typing import Dict, List, Optional
import json
from pathlib import Path
from app.core.logging import logger

# Primary configuration file path
CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "core" / "config" / "rss_sources.json"

# Fallback definition of trusted AI News RSS Sources
DEFAULT_RSS_SOURCES: List[Dict[str, str]] = [
    {
        "name": "OpenAI Blog",
        "base_url": "https://openai.com",
        "rss_url": "https://openai.com/news/rss.xml",
        "source_type": "RSS"
    },
    {
        "name": "Anthropic",
        "base_url": "https://www.anthropic.com",
        "rss_url": "https://www.anthropic.com/feed.xml",
        "source_type": "RSS"
    },
    {
        "name": "Google DeepMind",
        "base_url": "https://deepmind.google",
        "rss_url": "https://deepmind.google/blog/rss.xml",
        "source_type": "RSS"
    },
    {
        "name": "Google AI Blog",
        "base_url": "https://research.google",
        "rss_url": "https://research.google/blog/rss/",
        "source_type": "RSS"
    },
    {
        "name": "Meta AI",
        "base_url": "https://ai.meta.com",
        "rss_url": "https://ai.meta.com/blog/rss/",
        "source_type": "RSS"
    },
    {
        "name": "Mistral AI",
        "base_url": "https://mistral.ai",
        "rss_url": "https://mistral.ai/news/index.xml",
        "source_type": "RSS"
    },
    {
        "name": "Hugging Face Blog",
        "base_url": "https://huggingface.co",
        "rss_url": "https://huggingface.co/blog/feed.xml",
        "source_type": "RSS"
    },
    {
        "name": "Microsoft AI Blog",
        "base_url": "https://blogs.microsoft.com",
        "rss_url": "https://blogs.microsoft.com/ai/feed/",
        "source_type": "RSS"
    },
    {
        "name": "NVIDIA AI",
        "base_url": "https://blogs.nvidia.com",
        "rss_url": "https://blogs.nvidia.com/feed/",
        "source_type": "RSS"
    },
    {
        "name": "TechCrunch AI",
        "base_url": "https://techcrunch.com",
        "rss_url": "https://techcrunch.com/category/artificial-intelligence/feed/",
        "source_type": "RSS"
    },
    {
        "name": "VentureBeat AI",
        "base_url": "https://venturebeat.com",
        "rss_url": "https://venturebeat.com/category/ai/feed/",
        "source_type": "RSS"
    }
]


def load_rss_sources(config_file: Optional[Path] = None) -> List[Dict[str, str]]:
    """
    Loads RSS source configurations from specified path or defaults.
    """
    target_path = config_file or CONFIG_PATH
    if target_path.exists():
        try:
            with open(target_path, "r", encoding="utf-8") as f:
                sources = json.load(f)
                if isinstance(sources, list) and len(sources) > 0:
                    return sources
        except Exception as exc:
            logger.error("Error reading RSS sources configuration from '%s': %s", target_path, exc)

    logger.info("Using default RSS sources configuration list (%d sources).", len(DEFAULT_RSS_SOURCES))
    return DEFAULT_RSS_SOURCES
