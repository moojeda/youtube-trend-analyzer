#!/usr/bin/env python3
"""Manually collect trending videos."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from database.connection import async_session_factory
from collectors.trending_collector import TrendingCollector
from analyzers.viral_score import ViralScoreCalculator
import structlog

logger = structlog.get_logger()


async def collect_trending():
    """Collect trending videos from YouTube."""
    logger.info("Starting manual collection...")

    async with async_session_factory() as session:
        collector = TrendingCollector(session)
        calculator = ViralScoreCalculator(session)

        # Collect trending videos
        videos = await collector.collect_trending(region_code="KR")
        logger.info(f"Collected {len(videos)} trending Shorts")

        # Calculate viral scores
        for video in videos[:10]:  # Analyze top 10
            try:
                score, grade = await calculator.analyze_video(video["video_id"])
                logger.info(f"  - {video['title'][:40]}... | Score: {score} ({grade})")
            except Exception as e:
                logger.error(f"Failed to analyze: {e}")

        await session.commit()

    logger.info("Collection complete!")


async def collect_by_category(category_id: int):
    """Collect videos for a specific category."""
    logger.info(f"Collecting for category {category_id}...")

    async with async_session_factory() as session:
        collector = TrendingCollector(session)
        calculator = ViralScoreCalculator(session)

        videos = await collector.collect_by_keywords(category_id, max_results_per_keyword=10)
        logger.info(f"Collected {len(videos)} videos")

        for video in videos[:5]:
            try:
                score, grade = await calculator.analyze_video(video["video_id"])
                logger.info(f"  - {video['title'][:40]}... | Score: {score} ({grade})")
            except Exception as e:
                logger.error(f"Failed: {e}")

        await session.commit()

    logger.info("Category collection complete!")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        category_id = int(sys.argv[1])
        asyncio.run(collect_by_category(category_id))
    else:
        asyncio.run(collect_trending())
