"""
AI Generation Batch Runner & CLI Entrypoint.
Loads pending news articles from PostgreSQL, generates multi-platform AI copy,
stores GeneratedContent records with status PENDING_REVIEW, and prints execution statistics.

Run via CLI:
python -m app.services.ai.generation_runner
"""

import asyncio
from typing import Dict
from app.database.session import AsyncSessionLocal
from app.services.ai.generation_service import GenerationService
from app.core.logging import logger


class GenerationRunner:
    """Batch CLI runner orchestrating AI content generation."""

    def __init__(self, service: GenerationService):
        self.service = service

    async def run(self) -> Dict[str, int]:
        """Runs the generation process and returns statistics dictionary."""
        return await self.service.process_pending_articles()


async def main():
    """CLI execution entrypoint."""
    print("=" * 60)
    print("AI Content Agent - AI Generation Runner")
    print("=" * 60)

    async with AsyncSessionLocal() as session:
        service = GenerationService(session)
        runner = GenerationRunner(service)
        stats = await runner.run()

    print("\nGeneration Results:")
    print(f"  Processed: {stats['processed']}")
    print(f"  Generated: {stats['generated']}")
    print(f"  Skipped:   {stats['skipped']}")
    print(f"  Failed:    {stats['failed']}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
