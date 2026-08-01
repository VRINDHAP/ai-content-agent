"""
Database Duplicate Checker Service.
Queries PostgreSQL news table to filter out previously collected article URLs.
"""

from typing import List, Set
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.news import News
from app.services.news.news_parser import ParsedNewsItem
from app.core.logging import logger


class DuplicateChecker:
    """Asynchronous duplicate article checker querying existing database URLs."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def filter_duplicates(self, items: List[ParsedNewsItem]) -> tuple[List[ParsedNewsItem], int]:
        """
        Given a list of ParsedNewsItem objects, checks database for existing URLs.
        Returns a tuple of (new_items_to_insert, count_of_skipped_duplicates).
        """
        if not items:
            return [], 0

        urls = [item.url for item in items]

        # Execute query to fetch all matching URLs from the database
        statement = select(News.url).where(News.url.in_(urls))
        result = await self.db.execute(statement)
        existing_urls: Set[str] = set(result.scalars().all())

        new_items: List[ParsedNewsItem] = []
        skipped_count = 0

        for item in items:
            if item.url in existing_urls:
                skipped_count += 1
            else:
                new_items.append(item)
                # Add to set locally to prevent duplicates within the same batch payload
                existing_urls.add(item.url)

        if skipped_count > 0:
            logger.info("Duplicates skipped: %d existing articles filtered out", skipped_count)

        return new_items, skipped_count
