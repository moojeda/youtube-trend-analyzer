from datetime import datetime
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from config.settings import settings
from database.connection import async_session_factory
from services.trend_service import TrendService
import structlog

logger = structlog.get_logger()

scheduler = AsyncIOScheduler(timezone=settings.scheduler_timezone)


async def collect_trending_job():
    """Job: Collect and analyze trending videos."""
    logger.info("Running trending collection job")
    async with async_session_factory() as session:
        try:
            service = TrendService(session)
            result = await service.collect_and_analyze_trending()
            await session.commit()
            logger.info("Trending job complete", result=result)
        except Exception as e:
            logger.error("Trending job failed", error=str(e))
            await session.rollback()


async def collect_keywords_job():
    """Job: Collect videos by keywords for all categories."""
    logger.info("Running keyword collection job")
    async with async_session_factory() as session:
        try:
            service = TrendService(session)
            from database.repository import CategoryRepository

            category_repo = CategoryRepository(session)
            categories = await category_repo.get_all_active()

            for category in categories:
                result = await service.collect_and_analyze_category(category.id)
                logger.info("Category collected", category=category.name, result=result)

            await session.commit()
            logger.info("Keyword collection job complete", categories=len(categories))
        except Exception as e:
            logger.error("Keyword collection job failed", error=str(e))
            await session.rollback()


async def track_channels_job():
    """Job: Track videos from monitored channels."""
    logger.info("Running channel tracking job")
    async with async_session_factory() as session:
        try:
            from collectors.channel_tracker import ChannelTracker

            tracker = ChannelTracker(session)
            result = await tracker.track_all_channels()
            await session.commit()
            logger.info("Channel tracking job complete", result=result)
        except Exception as e:
            logger.error("Channel tracking job failed", error=str(e))
            await session.rollback()


async def update_metrics_job():
    """Job: Update metrics for existing videos."""
    logger.info("Running metrics update job")
    async with async_session_factory() as session:
        try:
            from database.repository import VideoRepository
            from analyzers.viral_score import ViralScoreCalculator

            video_repo = VideoRepository(session)
            calculator = ViralScoreCalculator(session)

            # Get recent viral videos
            videos = await video_repo.get_viral_videos(min_score=50.0, limit=100)

            updated = 0
            for video in videos:
                try:
                    await calculator.analyze_video(video.video_id)
                    updated += 1
                except Exception as e:
                    logger.error("Failed to update video", video_id=video.video_id, error=str(e))

            await session.commit()
            logger.info("Metrics update job complete", updated=updated)
        except Exception as e:
            logger.error("Metrics update job failed", error=str(e))
            await session.rollback()


async def daily_report_job():
    """Job: Generate daily reports for all categories."""
    logger.info("Running daily report job")
    async with async_session_factory() as session:
        try:
            service = TrendService(session)
            from database.repository import CategoryRepository

            category_repo = CategoryRepository(session)
            categories = await category_repo.get_all_active()

            for category in categories:
                result = await service.generate_daily_report(category.id)
                logger.info("Report generated", category=category.name)

            await session.commit()
            logger.info("Daily report job complete", categories=len(categories))
        except Exception as e:
            logger.error("Daily report job failed", error=str(e))
            await session.rollback()


def setup_scheduler():
    """Configure and start the scheduler with all jobs."""

    # Trending collection - every 1 hour
    scheduler.add_job(
        collect_trending_job,
        trigger=IntervalTrigger(hours=1),
        id="collect_trending",
        name="Collect Trending Videos",
        replace_existing=True,
    )

    # Keyword search - every 6 hours
    scheduler.add_job(
        collect_keywords_job,
        trigger=IntervalTrigger(hours=6),
        id="collect_keywords",
        name="Collect Videos by Keywords",
        replace_existing=True,
    )

    # Channel tracking - every 3 hours
    scheduler.add_job(
        track_channels_job,
        trigger=IntervalTrigger(hours=3),
        id="track_channels",
        name="Track Channel Videos",
        replace_existing=True,
    )

    # Metrics update - every 12 hours
    scheduler.add_job(
        update_metrics_job,
        trigger=IntervalTrigger(hours=12),
        id="update_metrics",
        name="Update Video Metrics",
        replace_existing=True,
    )

    # Daily report - every day at 9 AM KST
    scheduler.add_job(
        daily_report_job,
        trigger=CronTrigger(hour=9, minute=0),
        id="daily_report",
        name="Generate Daily Reports",
        replace_existing=True,
    )

    scheduler.start()
    logger.info("Scheduler started with all jobs configured")


def shutdown_scheduler():
    """Shutdown the scheduler."""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler shutdown")
