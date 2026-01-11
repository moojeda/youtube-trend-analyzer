from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from collectors.trending_collector import TrendingCollector
from collectors.channel_tracker import ChannelTracker
from analyzers.viral_score import ViralScoreCalculator
from analyzers.pattern_detector import PatternDetector
from analyzers.ai_analyzer import AIAnalyzer
from database.repository import VideoRepository, CategoryRepository
from services.notification_service import NotificationService
from config.settings import settings
import structlog

logger = structlog.get_logger()


class TrendService:
    """Main service for trend analysis operations."""

    VIRAL_THRESHOLD = 80.0

    def __init__(self, session: AsyncSession):
        self.session = session
        self.trending_collector = TrendingCollector(session)
        self.channel_tracker = ChannelTracker(session)
        self.viral_calculator = ViralScoreCalculator(session)
        self.pattern_detector = PatternDetector(session)
        self.ai_analyzer = AIAnalyzer(session)
        self.notification_service = NotificationService(session)
        self.video_repo = VideoRepository(session)
        self.category_repo = CategoryRepository(session)

    async def collect_and_analyze_trending(self) -> Dict[str, Any]:
        """
        Collect trending videos and analyze them.

        Returns:
            Summary of collection and analysis results
        """
        logger.info("Starting trending collection and analysis")

        # Collect trending videos
        videos = await self.trending_collector.collect_trending()

        # Analyze viral scores
        analyzed = 0
        viral_videos = []

        for video_data in videos:
            try:
                score, grade = await self.viral_calculator.analyze_video(
                    video_data["video_id"]
                )
                analyzed += 1

                if score >= self.VIRAL_THRESHOLD:
                    viral_videos.append({
                        "video_id": video_data["video_id"],
                        "title": video_data["title"],
                        "score": score,
                        "grade": grade,
                    })

            except Exception as e:
                logger.error(
                    "Failed to analyze video",
                    video_id=video_data.get("video_id"),
                    error=str(e),
                )

        # Notify about viral videos
        for viral in viral_videos:
            await self.notification_service.notify_viral_detected(
                video_id=viral["video_id"],
                title=viral["title"],
                score=viral["score"],
            )

        await self.session.commit()

        result = {
            "collected": len(videos),
            "analyzed": analyzed,
            "viral_detected": len(viral_videos),
            "viral_videos": viral_videos,
            "timestamp": datetime.utcnow().isoformat(),
        }

        logger.info("Trending collection complete", **result)
        return result

    async def collect_and_analyze_category(self, category_id: int) -> Dict[str, Any]:
        """
        Collect and analyze videos for a specific category.

        Args:
            category_id: Category ID to process

        Returns:
            Summary of results
        """
        category = await self.category_repo.get_by_id(category_id)
        if not category:
            logger.warning("Category not found", category_id=category_id)
            return {"error": "Category not found"}

        logger.info("Processing category", category=category.name)

        # Collect by keywords
        videos = await self.trending_collector.collect_by_keywords(category_id)

        # Track channels
        channel_results = await self.channel_tracker.track_category_channels(category_id)

        # Analyze viral scores
        analyzed = 0
        for video in await self.video_repo.get_recent_by_category(category_id, limit=100):
            try:
                await self.viral_calculator.analyze_video(video.video_id)
                analyzed += 1
            except Exception as e:
                logger.error("Analysis failed", video_id=video.video_id, error=str(e))

        await self.session.commit()

        return {
            "category": category.name,
            "category_id": category_id,
            "videos_collected": len(videos),
            "channels_tracked": len(channel_results),
            "videos_analyzed": analyzed,
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def generate_daily_report(self, category_id: int) -> Dict[str, Any]:
        """
        Generate daily trend report for a category.

        Args:
            category_id: Category ID

        Returns:
            Report data
        """
        category = await self.category_repo.get_by_id(category_id)
        if not category:
            return {"error": "Category not found"}

        logger.info("Generating daily report", category=category.name)

        # Run AI analysis (which saves the report)
        analysis = await self.ai_analyzer.analyze_trends(category_id)
        await self.session.commit()

        # Notify
        await self.notification_service.notify_daily_report(
            category_id=category_id,
            category_name=category.name,
        )

        return {
            "category": category.name,
            "analysis": analysis,
            "generated_at": datetime.utcnow().isoformat(),
        }

    async def run_full_pipeline(self) -> Dict[str, Any]:
        """
        Run the full collection and analysis pipeline for all categories.

        Returns:
            Complete pipeline results
        """
        logger.info("Starting full pipeline")

        results = {
            "trending": await self.collect_and_analyze_trending(),
            "categories": {},
            "reports": {},
        }

        categories = await self.category_repo.get_all_active()

        for category in categories:
            try:
                results["categories"][category.name] = await self.collect_and_analyze_category(
                    category.id
                )
                results["reports"][category.name] = await self.generate_daily_report(
                    category.id
                )
            except Exception as e:
                logger.error(
                    "Category pipeline failed",
                    category=category.name,
                    error=str(e),
                )
                results["categories"][category.name] = {"error": str(e)}

        await self.session.commit()

        logger.info("Full pipeline complete")
        return results
