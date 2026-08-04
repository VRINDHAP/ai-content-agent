"""
News Collector Engine & CLI Entrypoint.
Orchestrates loading RSS sources, fetching feed entries asynchronously,
parsing contents, filtering by publication age (last 24 hours), duplicate checking by URL,
and storing recent articles in PostgreSQL.

Run via CLI:
python -m app.services.news.news_collector
"""

import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import logger
from app.database.session import AsyncSessionLocal
from app.services.news.duplicate_checker import DuplicateChecker
from app.services.news.news_parser import NewsParser
from app.services.news.news_storage import NewsStorage
from app.services.news.rss_fetcher import RSSFetcher
from app.services.news.rss_sources import load_rss_sources


class NewsCollectorEngine:
    """Primary orchestration engine for collecting news articles from RSS sources."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.fetcher = RSSFetcher()
        self.duplicate_checker = DuplicateChecker(db)
        self.storage = NewsStorage(db)

    async def run(self) -> Dict[str, Any]:
        """
        Executes news collection cycle across all configured RSS feeds.
        Filters articles published within NEWS_MAX_AGE_HOURS (24 hours).
        Limits fetched articles per source up to MAX_ARTICLES_PER_SOURCE (10).
        Performs duplicate checking by URL against PostgreSQL.
        Returns execution statistics dictionary per source and grand totals.
        """
        sources = load_rss_sources()
        now = datetime.now(timezone.utc)
        max_age_hours = settings.NEWS_MAX_AGE_HOURS
        cutoff_time = now - timedelta(hours=max_age_hours)

        per_source_stats: List[Dict[str, Any]] = []

        total_fetched = 0
        total_recent = 0
        total_inserted = 0
        total_skipped_duplicate = 0
        total_skipped_old = 0
        total_failed = 0

        logger.info(
            "Starting News Collection Engine for %d sources (max_age: %dh, max_articles_per_source: %d)...",
            len(sources),
            max_age_hours,
            settings.MAX_ARTICLES_PER_SOURCE
        )

        for source_cfg in sources:
            source_name = source_cfg.get("name", "Unknown Source")
            rss_url = source_cfg.get("rss_url")

            if not rss_url:
                logger.warning("Source '%s' missing rss_url. Skipping.", source_name)
                stat = {
                    "source": source_name,
                    "fetched": 0,
                    "recent": 0,
                    "inserted": 0,
                    "skipped_duplicate": 0,
                    "skipped_old": 0,
                    "failed": 1
                }
                per_source_stats.append(stat)
                total_failed += 1
                continue

            # Fetch feed data asynchronously limited by MAX_ARTICLES_PER_SOURCE
            raw_feed = await self.fetcher.fetch_feed(
                rss_url,
                source_name,
                max_articles=settings.MAX_ARTICLES_PER_SOURCE
            )

            if not raw_feed or not raw_feed.get("entries"):
                stat = {
                    "source": source_name,
                    "fetched": 0,
                    "recent": 0,
                    "inserted": 0,
                    "skipped_duplicate": 0,
                    "skipped_old": 0,
                    "failed": 1
                }
                per_source_stats.append(stat)
                total_failed += 1
                continue

            entries = raw_feed["entries"]
            fetched_count = len(entries)
            total_fetched += fetched_count

            # Parse entries into normalized ParsedNewsItem objects
            # Note: NewsParser skips entries missing title, url, or publication date (Requirement 9)
            parsed_items = NewsParser.parse_entries(entries)
            missing_date_or_invalid_count = fetched_count - len(parsed_items)

            # Age Filtering: Only collect articles published within the last 24 hours (Requirement 1, 2, 8)
            recent_items = []
            skipped_old_count = missing_date_or_invalid_count

            for item in parsed_items:
                if item.published_at and item.published_at >= cutoff_time:
                    recent_items.append(item)
                else:
                    skipped_old_count += 1

            recent_count = len(recent_items)
            total_recent += recent_count
            total_skipped_old += skipped_old_count

            if skipped_old_count > 0:
                logger.info(
                    "Skipped (old/no date): %d articles older than %dh or missing publication date for '%s'",
                    skipped_old_count,
                    max_age_hours,
                    source_name
                )

            # Duplicate checking by URL against PostgreSQL (Requirement 5)
            new_recent_items, skipped_duplicate_count = await self.duplicate_checker.filter_duplicates(recent_items)
            total_skipped_duplicate += skipped_duplicate_count

            # Store only recent non-duplicate articles in PostgreSQL (Requirement 7)
            inserted_count = 0
            if new_recent_items:
                source_model = await self.storage.get_or_create_source(source_cfg)
                inserted_count = await self.storage.store_news_items(source_model, new_recent_items)
                total_inserted += inserted_count

            source_stat = {
                "source": source_name,
                "fetched": fetched_count,
                "recent": recent_count,
                "inserted": inserted_count,
                "skipped_duplicate": skipped_duplicate_count,
                "skipped_old": skipped_old_count,
                "failed": 0
            }
            per_source_stats.append(source_stat)

        summary = {
            "per_source": per_source_stats,
            "totals": {
                "fetched": total_fetched,
                "recent": total_recent,
                "inserted": total_inserted,
                "skipped_duplicate": total_skipped_duplicate,
                "skipped_old": total_skipped_old,
                "failed": total_failed
            }
        }

        logger.info(
            "News Collection Cycle Finished. Totals: Fetched=%d, Recent=%d, Inserted=%d, Skipped(dup)=%d, Skipped(old)=%d, Failed=%d",
            total_fetched,
            total_recent,
            total_inserted,
            total_skipped_duplicate,
            total_skipped_old,
            total_failed
        )

        return summary


async def main():
    """CLI execution entrypoint."""
    async with AsyncSessionLocal() as session:
        engine = NewsCollectorEngine(session)
        summary = await engine.run()

    print("\n" + "=" * 90)
    print("AI Content Agent - News Collection Engine Statistics")
    print("=" * 90)
    header = f"{'Source':<24} | {'Fetched':<7} | {'Recent':<6} | {'Inserted':<8} | {'Skipped (duplicate)':<19} | {'Skipped (old)':<13} | {'Failed':<6}"
    print(header)
    print("-" * 90)

    for item in summary["per_source"]:
        print(
            f"{item['source']:<24} | "
            f"{item['fetched']:<7} | "
            f"{item['recent']:<6} | "
            f"{item['inserted']:<8} | "
            f"{item['skipped_duplicate']:<19} | "
            f"{item['skipped_old']:<13} | "
            f"{item['failed']:<6}"
        )

    print("-" * 90)
    t = summary["totals"]
    print(
        f"{'TOTAL':<24} | "
        f"{t['fetched']:<7} | "
        f"{t['recent']:<6} | "
        f"{t['inserted']:<8} | "
        f"{t['skipped_duplicate']:<19} | "
        f"{t['skipped_old']:<13} | "
        f"{t['failed']:<6}"
    )
    print("=" * 90 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
