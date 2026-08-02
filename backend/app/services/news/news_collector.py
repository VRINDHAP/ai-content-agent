"""
News Collector Engine & CLI Entrypoint.
Orchestrates reading RSS sources config, fetching feed entries asynchronously,
parsing contents, filtering duplicates against PostgreSQL, and storing new articles.

Run via CLI:
python -m app.services.news.news_collector
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, List
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import AsyncSessionLocal
from app.services.news.duplicate_checker import DuplicateChecker
from app.services.news.news_parser import NewsParser
from app.services.news.news_storage import NewsStorage
from app.services.news.rss_fetcher import RSSFetcher
from app.core.logging import logger

CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "core" / "config" / "rss_sources.json"


class NewsCollectorEngine:
    """Primary orchestration engine for collecting news articles from RSS sources."""

    def __init__(self, db: AsyncSession, config_file: Path = CONFIG_PATH):
        self.db = db
        self.config_file = config_file
        self.fetcher = RSSFetcher()
        self.duplicate_checker = DuplicateChecker(db)
        self.storage = NewsStorage(db)

    def load_sources_config(self) -> List[Dict[str, str]]:
        """Loads configured RSS sources from JSON configuration file."""
        if not self.config_file.exists():
            logger.error("Configuration file not found at '%s'", self.config_file)
            return []

        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                sources = json.load(f)
                return sources
        except Exception as exc:
            logger.error("Failed to load RSS sources configuration: %s", exc)
            return []

    async def run(self) -> Dict[str, int]:
        """
        Executes the news collection cycle across all configured RSS feeds.
        Returns execution statistics dictionary.
        """
        sources = self.load_sources_config()
        if not sources:
            logger.warning("No RSS sources configured to collect.")
            return {"fetched": 0, "inserted": 0, "skipped": 0, "failed_sources": 0}

        total_fetched = 0
        total_inserted = 0
        total_skipped = 0
        failed_sources_count = 0

        logger.info("Starting News Collection Engine for %d sources...", len(sources))

        for source_cfg in sources:
            source_name = source_cfg.get("name", "Unknown Source")
            rss_url = source_cfg.get("rss_url")

            if not rss_url:
                logger.warning("Source '%s' missing rss_url. Skipping.", source_name)
                failed_sources_count += 1
                continue

            # Fetch feed data
            raw_feed = await self.fetcher.fetch_feed(rss_url, source_name)
            if not raw_feed or not raw_feed.get("entries"):
                failed_sources_count += 1
                continue

            entries = raw_feed["entries"]
            fetched_count = len(entries)
            total_fetched += fetched_count

            # Parse entries into normalized items
            parsed_items = NewsParser.parse_entries(entries)

            # Filter database duplicates
            new_items, skipped_count = await self.duplicate_checker.filter_duplicates(parsed_items)
            total_skipped += skipped_count

            # Persist new articles if any
            if new_items:
                source_model = await self.storage.get_or_create_source(source_cfg)
                inserted_count = await self.storage.store_news_items(source_model, new_items)
                total_inserted += inserted_count

        stats = {
            "fetched": total_fetched,
            "inserted": total_inserted,
            "skipped": total_skipped,
            "failed_sources": failed_sources_count
        }

        logger.info(
            "News Collection Cycle Finished. Statistics: Fetched=%d, Inserted=%d, Skipped=%d, Failed Sources=%d",
            stats["fetched"],
            stats["inserted"],
            stats["skipped"],
            stats["failed_sources"]
        )

        return stats


async def main():
    """CLI execution entrypoint."""
    print("=" * 60)
    print("AI Content Agent - News Collection Engine")
    print("=" * 60)

    async with AsyncSessionLocal() as session:
        engine = NewsCollectorEngine(session)
        stats = await engine.run()

    print("\nCollection Results:")
    print(f"  Fetched: {stats['fetched']}")
    print(f"  Inserted: {stats['inserted']}")
    print(f"  Skipped: {stats['skipped']}")
    print(f"  Failed Sources: {stats['failed_sources']}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
