"""
News Article Feed Parser & Normalizer.
Extracts title, url, author, published_at timestamp, and summary/content from feed entries.
"""

import calendar
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.core.logging import logger


@dataclass
class ParsedNewsItem:
    """Standardized representation of a parsed news entry."""
    title: str
    url: str
    author: Optional[str]
    published_at: Optional[datetime]
    content: Optional[str]
    summary: Optional[str]


class NewsParser:
    """Parses raw feedparser entries into normalized ParsedNewsItem objects."""

    @staticmethod
    def parse_entry(entry: Dict[str, Any]) -> Optional[ParsedNewsItem]:
        """
        Parses a single feed entry into a ParsedNewsItem instance.
        Validates required fields (title, url, published_at).
        Skips articles without a publication date.
        """
        title = entry.get("title", "").strip()
        url = entry.get("link", "").strip()

        if not title or not url:
            logger.debug("Skipping entry missing title or URL: %s", entry)
            return None

        # Extract & parse published timestamp (Required by Rule 9)
        published_at = NewsParser._extract_date(entry)
        if not published_at:
            logger.debug("Skipping entry missing publication date: '%s'", title)
            return None

        # Extract Author
        author = entry.get("author") or entry.get("author_detail", {}).get("name")
        if isinstance(author, str):
            author = author.strip()

        # Extract summary and content
        summary = entry.get("summary") or entry.get("description")
        if isinstance(summary, str):
            summary = summary.strip()

        content = None
        if "content" in entry and isinstance(entry["content"], list) and len(entry["content"]) > 0:
            content = entry["content"][0].get("value")
        elif not summary:
            content = summary

        if isinstance(content, str):
            content = content.strip()

        return ParsedNewsItem(
            title=title,
            url=url,
            author=author,
            published_at=published_at,
            content=content,
            summary=summary
        )

    @staticmethod
    def _extract_date(entry: Dict[str, Any]) -> Optional[datetime]:
        """Parses entry publication timestamp into a timezone-aware UTC datetime. Returns None if missing."""
        parsed_time = entry.get("published_parsed") or entry.get("updated_parsed")
        if parsed_time:
            try:
                dt = datetime.fromtimestamp(calendar.timegm(parsed_time), tz=timezone.utc)
                return dt
            except Exception as exc:
                logger.debug("Failed to parse timestamp struct for entry '%s': %s", entry.get("title"), exc)

        return None

    @classmethod
    def parse_entries(cls, entries: List[Dict[str, Any]]) -> List[ParsedNewsItem]:
        """Parses a list of feed entries into normalized ParsedNewsItem objects."""
        parsed_items: List[ParsedNewsItem] = []
        for entry in entries:
            item = cls.parse_entry(entry)
            if item:
                parsed_items.append(item)
        return parsed_items
