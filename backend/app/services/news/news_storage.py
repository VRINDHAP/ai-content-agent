"""
News Storage Service.
Persists NewsSource definitions and new News articles into PostgreSQL using SQLAlchemy 2.0.
"""

from typing import Dict, List
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.news import News, NewsStatus
from app.models.news_source import NewsSource
from app.services.news.news_parser import ParsedNewsItem
from app.core.logging import logger


class NewsStorage:
    """Handles persistence of sources and news entries into the database."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_source(self, source_config: Dict[str, str]) -> NewsSource:
        """
        Retrieves existing NewsSource by name, or creates a new one if not found.
        """
        name = source_config["name"]
        base_url = source_config["base_url"]
        rss_url = source_config.get("rss_url")
        source_type = source_config.get("source_type", "RSS")

        statement = select(NewsSource).where(NewsSource.name == name)
        result = await self.db.execute(statement)
        source = result.scalars().first()

        if not source:
            source = NewsSource(
                name=name,
                base_url=base_url,
                rss_url=rss_url,
                source_type=source_type,
                is_active=True
            )
            self.db.add(source)
            await self.db.commit()
            await self.db.refresh(source)
            logger.info("Created new NewsSource entry in database: '%s'", name)

        return source

    async def store_news_items(
        self,
        news_source: NewsSource,
        items: List[ParsedNewsItem]
    ) -> int:
        """
        Inserts a list of new ParsedNewsItem objects into the news table.
        Returns the number of successfully inserted articles.
        """
        if not items:
            return 0

        news_models: List[News] = []
        for item in items:
            news_record = News(
                news_source_id=news_source.id,
                title=item.title,
                url=item.url,
                author=item.author,
                published_at=item.published_at,
                content=item.content,
                summary=item.summary,
                importance_score=0.0,
                status=NewsStatus.NEW
            )
            news_models.append(news_record)

        self.db.add_all(news_models)
        await self.db.commit()

        inserted_count = len(news_models)
        logger.info("Articles inserted: %d new articles saved for '%s'", inserted_count, news_source.name)
        return inserted_count
