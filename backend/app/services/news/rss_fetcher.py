"""
Asynchronous RSS Feed Fetcher.
Retrieves raw RSS/Atom feed contents using HTTPX and parses them with feedparser.
Isolates exceptions so failed feeds do not block other sources.
"""

from typing import Any, Dict, List, Optional
import feedparser
import httpx
from app.core.logging import logger

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36 AI-Content-Agent/1.0"
    ),
    "Accept": "application/rss+xml, application/xml, text/xml, application/atom+xml, */*"
}


class RSSFetcher:
    """Async RSS fetcher retrieving feed payloads."""

    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout

    async def fetch_feed(self, rss_url: str, source_name: str) -> Optional[Dict[str, Any]]:
        """
        Asynchronously fetches an RSS feed URL and parses the XML feed data.
        Returns parsed feed dictionary if successful, or None on failure.
        """
        logger.info("Source started: Fetching feed for '%s' (%s)", source_name, rss_url)
        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True, headers=HEADERS) as client:
                response = await client.get(rss_url)
                response.raise_for_status()

            parsed_feed = feedparser.parse(response.text)

            if parsed_feed.bozo and not parsed_feed.entries:
                logger.warning(
                    "Feed parsing warning for '%s': %s",
                    source_name,
                    getattr(parsed_feed, "bozo_exception", "Malformed feed structure")
                )
                return None

            entry_count = len(parsed_feed.entries)
            logger.info("Articles fetched: %d entries retrieved from '%s'", entry_count, source_name)
            return {"feed": parsed_feed.feed, "entries": parsed_feed.entries}

        except httpx.HTTPStatusError as exc:
            logger.error("HTTP error %d while fetching '%s': %s", exc.response.status_code, source_name, exc)
            return None
        except httpx.RequestError as exc:
            logger.error("Network request failed for '%s': %s", source_name, exc)
            return None
        except Exception as exc:
            logger.error("Unexpected error fetching '%s': %s", source_name, exc, exc_info=True)
            return None
