from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from collectors.youtube_api import YouTubeAPI
from database.repository import VideoRepository, ChannelRepository, CategoryRepository
from config.settings import settings
import structlog

logger = structlog.get_logger()


class ChannelTracker:
    """Tracker for monitoring specific YouTube channels."""

    def __init__(self, session: AsyncSession, youtube_api: Optional[YouTubeAPI] = None):
        self.session = session
        self.youtube_api = youtube_api or YouTubeAPI()
        self.video_repo = VideoRepository(session)
        self.channel_repo = ChannelRepository(session)
        self.category_repo = CategoryRepository(session)

    async def track_channel(
        self,
        channel_id: str,
        category_id: Optional[int] = None,
        max_videos: int = 20,
    ) -> List[Dict[str, Any]]:
        """
        Track a single channel for new videos.

        Args:
            channel_id: YouTube channel ID
            category_id: Category to associate with videos
            max_videos: Maximum videos to fetch

        Returns:
            List of collected video data
        """
        logger.info("Tracking channel", channel_id=channel_id)

        # Update channel info
        channel_info = await self.youtube_api.get_channel_info(channel_id)
        if not channel_info:
            logger.warning("Channel not found", channel_id=channel_id)
            return []

        channel = await self.channel_repo.create_or_update(
            channel_id=channel_id,
            name=channel_info["name"],
            subscriber_count=channel_info["subscriber_count"],
            category_id=category_id,
        )

        # Get recent videos
        published_after = datetime.utcnow() - timedelta(days=settings.collection_days_limit)
        videos = await self.youtube_api.get_channel_videos(
            channel_id=channel_id,
            max_results=max_videos,
            published_after=published_after,
        )

        # Filter for Shorts and save
        saved_videos = []
        for video_data in videos:
            if not self.youtube_api.is_shorts(video_data):
                continue

            try:
                await self.video_repo.create_or_update(
                    video_id=video_data["video_id"],
                    youtube_channel_id=video_data["channel_id"],
                    title=video_data["title"],
                    published_at=video_data["published_at"],
                    category_id=category_id,
                    channel_id=channel.id,
                    description=video_data.get("description"),
                    tags=video_data.get("tags", []),
                    duration=video_data.get("duration"),
                    view_count=video_data.get("view_count", 0),
                    like_count=video_data.get("like_count", 0),
                    comment_count=video_data.get("comment_count", 0),
                )
                saved_videos.append(video_data)
            except Exception as e:
                logger.error("Failed to save video", video_id=video_data.get("video_id"), error=str(e))

        logger.info(
            "Channel tracking complete",
            channel=channel_info["name"],
            videos_found=len(videos),
            shorts_saved=len(saved_videos),
        )
        return saved_videos

    async def track_category_channels(self, category_id: int) -> Dict[str, int]:
        """
        Track all channels in a category.

        Args:
            category_id: Category ID

        Returns:
            Dictionary of channel ID to video count
        """
        category = await self.category_repo.get_by_id(category_id)
        if not category:
            logger.warning("Category not found", category_id=category_id)
            return {}

        results = {}
        for channel_id in category.target_channels:
            videos = await self.track_channel(
                channel_id=channel_id,
                category_id=category_id,
            )
            results[channel_id] = len(videos)

        return results

    async def track_all_channels(self) -> Dict[str, Dict[str, int]]:
        """
        Track all channels across all active categories.

        Returns:
            Nested dictionary of category name to channel results
        """
        categories = await self.category_repo.get_all_active()
        all_results = {}

        for category in categories:
            if category.target_channels:
                results = await self.track_category_channels(category.id)
                all_results[category.name] = results

        return all_results

    async def update_channel_stats(self, channel_id: str) -> Optional[Dict[str, Any]]:
        """
        Update channel statistics.

        Args:
            channel_id: YouTube channel ID

        Returns:
            Updated channel info or None
        """
        channel_info = await self.youtube_api.get_channel_info(channel_id)
        if not channel_info:
            return None

        await self.channel_repo.create_or_update(
            channel_id=channel_id,
            name=channel_info["name"],
            subscriber_count=channel_info["subscriber_count"],
        )

        return channel_info
