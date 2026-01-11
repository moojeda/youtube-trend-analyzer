from datetime import datetime
from decimal import Decimal
from typing import Optional, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Video
from database.repository import VideoRepository, VideoSnapshotRepository, ChannelRepository
from config.settings import settings
import structlog

logger = structlog.get_logger()


class ViralScoreCalculator:
    """Calculator for viral score metrics."""

    GRADE_THRESHOLDS = [
        ("S", 90),
        ("A", 70),
        ("B", 50),
        ("C", 30),
        ("D", 0),
    ]

    def __init__(self, session: AsyncSession):
        self.session = session
        self.video_repo = VideoRepository(session)
        self.snapshot_repo = VideoSnapshotRepository(session)
        self.channel_repo = ChannelRepository(session)

    def calculate_views_per_hour(self, view_count: int, hours_since_upload: float) -> float:
        """Calculate views per hour."""
        if hours_since_upload <= 0:
            return 0.0
        return view_count / hours_since_upload

    def calculate_subscriber_ratio(self, view_count: int, subscriber_count: int) -> float:
        """Calculate view count to subscriber ratio."""
        if subscriber_count <= 0:
            return 0.0
        return view_count / subscriber_count

    def calculate_engagement_rate(
        self, like_count: int, comment_count: int, view_count: int
    ) -> float:
        """Calculate engagement rate."""
        if view_count <= 0:
            return 0.0
        return (like_count + comment_count) / view_count

    def calculate_viral_score(
        self,
        views_per_hour: float,
        subscriber_ratio: float,
        engagement_rate: float,
    ) -> float:
        """
        Calculate composite viral score.

        Formula:
        viral_score = (views_per_hour × 0.40)
                    + (subscriber_ratio × 100 × 0.35)
                    + (engagement_rate × 1000 × 0.25)

        Args:
            views_per_hour: Views divided by hours since upload
            subscriber_ratio: Views divided by subscriber count
            engagement_rate: (Likes + Comments) divided by views

        Returns:
            Viral score (0-100+ range)
        """
        # Normalize views_per_hour (assume 10000 views/hour is max normal)
        normalized_vph = min(views_per_hour / 100, 100)

        # Subscriber ratio already scaled by 100
        normalized_sr = min(subscriber_ratio * 100, 100)

        # Engagement rate scaled by 1000
        normalized_er = min(engagement_rate * 1000, 100)

        score = (
            normalized_vph * settings.viral_weight_views_per_hour
            + normalized_sr * settings.viral_weight_subscriber_ratio
            + normalized_er * settings.viral_weight_engagement_rate
        )

        return round(score, 4)

    def get_grade(self, score: float) -> str:
        """Get grade letter from score."""
        for grade, threshold in self.GRADE_THRESHOLDS:
            if score >= threshold:
                return grade
        return "D"

    async def analyze_video(
        self,
        video_id: str,
        subscriber_count: Optional[int] = None,
    ) -> Tuple[float, str]:
        """
        Analyze a video and calculate viral score.

        Args:
            video_id: YouTube video ID
            subscriber_count: Optional subscriber count override

        Returns:
            Tuple of (viral_score, grade)
        """
        video = await self.video_repo.get_by_video_id(video_id)
        if not video:
            logger.warning("Video not found", video_id=video_id)
            return 0.0, "D"

        # Get subscriber count from channel if not provided
        if subscriber_count is None and video.channel:
            channel = await self.channel_repo.get_by_channel_id(video.youtube_channel_id)
            if channel:
                subscriber_count = channel.subscriber_count or 0
            else:
                subscriber_count = 0

        hours = video.hours_since_upload
        views_per_hour = self.calculate_views_per_hour(video.view_count, hours)
        subscriber_ratio = self.calculate_subscriber_ratio(video.view_count, subscriber_count or 0)
        engagement_rate = self.calculate_engagement_rate(
            video.like_count, video.comment_count, video.view_count
        )

        score = self.calculate_viral_score(views_per_hour, subscriber_ratio, engagement_rate)
        grade = self.get_grade(score)

        # Update video with score
        await self.video_repo.create_or_update(
            video_id=video.video_id,
            youtube_channel_id=video.youtube_channel_id,
            title=video.title,
            published_at=video.published_at,
            category_id=video.category_id,
            channel_id=video.channel_id,
            view_count=video.view_count,
            like_count=video.like_count,
            comment_count=video.comment_count,
            viral_score=score,
            viral_grade=grade,
        )

        # Create snapshot
        await self.snapshot_repo.create(
            video_id=video.id,
            view_count=video.view_count,
            like_count=video.like_count,
            comment_count=video.comment_count,
            viral_score=score,
        )

        logger.info(
            "Viral score calculated",
            video_id=video_id,
            score=score,
            grade=grade,
            views_per_hour=views_per_hour,
            engagement_rate=engagement_rate,
        )

        return score, grade

    async def batch_analyze(self, video_ids: list[str]) -> dict[str, Tuple[float, str]]:
        """
        Analyze multiple videos.

        Args:
            video_ids: List of video IDs to analyze

        Returns:
            Dictionary of video_id to (score, grade) tuple
        """
        results = {}
        for video_id in video_ids:
            try:
                score, grade = await self.analyze_video(video_id)
                results[video_id] = (score, grade)
            except Exception as e:
                logger.error("Failed to analyze video", video_id=video_id, error=str(e))
                results[video_id] = (0.0, "D")

        return results
