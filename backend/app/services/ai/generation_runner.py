"""
AI Generation Batch Runner & CLI Entrypoint.
Queries database for all articles with NewsStatus.NEW, processes AI generation,
updates status, and outputs batch execution statistics.

Run via CLI:
python -m app.services.ai.generation_runner
"""

import asyncio
from typing import Dict
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import AsyncSessionLocal
from app.models.news import News, NewsStatus
from app.services.ai.content_generator import ContentGenerator
from app.core.logging import logger


class GenerationRunner:
    """Batch processing engine for generating AI content for new articles."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.generator = ContentGenerator(db)

    async def run(self) -> Dict[str, int]:
        """
        Queries all News items with status NEW and executes content generation.
        Returns execution statistics dictionary.
        """
        statement = (
            select(News)
            .options(selectinload(News.news_source))
            .where(News.status == NewsStatus.NEW)
        )
        result = await self.db.execute(statement)
        new_articles = list(result.scalars().all())

        total_processed = len(new_articles)
        success_count = 0
        failed_count = 0

        logger.info("Found %d articles with status NEW for AI generation.", total_processed)

        for article in new_articles:
            success = await self.generator.process_news_item(article)
            if success:
                success_count += 1
            else:
                failed_count += 1

        stats = {
            "processed": total_processed,
            "success": success_count,
            "failed": failed_count
        }

        logger.info(
            "AI Generation Batch Finished. Statistics: Processed=%d, Success=%d, Failed=%d",
            stats["processed"],
            stats["success"],
            stats["failed"]
        )

        return stats


async def main():
    """CLI execution entrypoint."""
    print("=" * 60)
    print("AI Content Agent - AI Generation Runner")
    print("=" * 60)

    async with AsyncSessionLocal() as session:
        runner = GenerationRunner(session)
        stats = await runner.run()

    print("\nGeneration Results:")
    print(f"  Processed: {stats['processed']}")
    print(f"  Success:   {stats['success']}")
    print(f"  Failed:    {stats['failed']}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
