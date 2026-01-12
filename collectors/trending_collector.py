from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from collectors.youtube_api import YouTubeAPI
from database.repository import VideoRepository, CategoryRepository, ChannelRepository
from config.settings import settings
import structlog

logger = structlog.get_logger()


class TrendingCollector:
    """Collector for trending and popular YouTube Shorts."""

    def __init__(self, session: AsyncSession, youtube_api: Optional[YouTubeAPI] = None):
        self.session = session
        self.youtube_api = youtube_api or YouTubeAPI()
        self.video_repo = VideoRepository(session)
        self.category_repo = CategoryRepository(session)
        self.channel_repo = ChannelRepository(session)

    async def collect_trending(self, region_code: str = "KR") -> List[Dict[str, Any]]:
        """
        Collect trending videos and filter for Shorts.

        Args:
            region_code: ISO 3166-1 alpha-2 country code

        Returns:
            List of collected video data
        """
        logger.info("Starting trending collection", region=region_code)

        videos = await self.youtube_api.get_trending_videos(
            region_code=region_code,
            max_results=50,
        )

        shorts = [v for v in videos if self.youtube_api.is_shorts(v)]

        saved_videos = []
        for video_data in shorts:
            try:
                video = await self._save_video(video_data)
                saved_videos.append(video_data)
            except Exception as e:
                logger.error("Failed to save video", video_id=video_data.get("video_id"), error=str(e))

        logger.info(
            "Trending collection complete",
            total=len(videos),
            shorts=len(shorts),
            saved=len(saved_videos),
        )
        return saved_videos

    async def collect_by_keywords(
        self,
        category_id: int,
        max_results_per_keyword: int = 20,
    ) -> List[Dict[str, Any]]:
        """
        Collect videos by category keywords.

        Args:
            category_id: Category ID to collect for
            max_results_per_keyword: Max videos per keyword search

        Returns:
            List of collected video data
        """
        category = await self.category_repo.get_by_id(category_id)
        if not category:
            logger.warning("Category not found", category_id=category_id)
            return []

        logger.info("Starting keyword collection", category=category.name)

        published_after = datetime.utcnow() - timedelta(days=settings.collection_days_limit)
        all_videos = []
        seen_ids = set()

        for keyword in category.keywords:
            try:
                videos = await self.youtube_api.search_videos(
                    query=keyword,
                    max_results=max_results_per_keyword,
                    published_after=published_after,
                )

                for video_data in videos:
                    video_id = video_data.get("video_id")
                    if video_id and video_id not in seen_ids:
                        seen_ids.add(video_id)
                        video_data["category_id"] = category_id

                        try:
                            await self._save_video(video_data, category_id=category_id)
                            all_videos.append(video_data)
                        except Exception as e:
                            logger.error("Failed to save video", video_id=video_id, error=str(e))

            except Exception as e:
                logger.error("Keyword search failed", keyword=keyword, error=str(e))

        logger.info(
            "Keyword collection complete",
            category=category.name,
            keywords_count=len(category.keywords),
            videos_collected=len(all_videos),
        )
        return all_videos

    async def collect_all_categories(self) -> Dict[str, int]:
        """
        Collect videos for all active categories.

        Returns:
            Dictionary of category name to video count
        """
        categories = await self.category_repo.get_all_active()
        results = {}

        for category in categories:
            videos = await self.collect_by_keywords(category.id)
            results[category.name] = len(videos)

        return results

    async def _save_video(
        self,
        video_data: Dict[str, Any],
        category_id: Optional[int] = None,
    ):
        """Save video and channel to database."""
        # Check if channel exists and has subscriber count
        existing_channel = await self.channel_repo.get_by_channel_id(video_data["channel_id"])
        subscriber_count = None

        # Fetch subscriber count if channel is new or has no subscriber data
        if not existing_channel or not existing_channel.subscriber_count:
            try:
                channel_info = await self.youtube_api.get_channel_info(video_data["channel_id"])
                if channel_info:
                    subscriber_count = channel_info.get("subscriber_count")
            except Exception as e:
                logger.warning("Failed to fetch channel info", channel_id=video_data["channel_id"], error=str(e))

        # Get or create channel
        channel = await self.channel_repo.create_or_update(
            channel_id=video_data["channel_id"],
            name=video_data["channel_title"],
            category_id=category_id,
            subscriber_count=subscriber_count,
        )

        # Save video
        return await self.video_repo.create_or_update(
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
