import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import httpx
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config.settings import settings
import structlog

logger = structlog.get_logger()


class YouTubeAPI:
    """Wrapper for YouTube Data API v3."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.youtube_api_key
        self._service = None
        self._quota_used = 0

    @property
    def service(self):
        """Lazy initialization of YouTube API service."""
        if self._service is None:
            self._service = build("youtube", "v3", developerKey=self.api_key)
        return self._service

    @property
    def quota_used(self) -> int:
        """Return current quota usage estimate."""
        return self._quota_used

    def _track_quota(self, cost: int) -> None:
        """Track API quota usage."""
        self._quota_used += cost
        logger.debug("API quota used", cost=cost, total=self._quota_used)

    @staticmethod
    def parse_duration(duration: str) -> int:
        """Parse ISO 8601 duration to seconds."""
        match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration)
        if not match:
            return 0
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)
        return hours * 3600 + minutes * 60 + seconds

    @staticmethod
    def parse_datetime(date_str: str) -> datetime:
        """Parse ISO 8601 datetime string."""
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))

    async def search_videos(
        self,
        query: str,
        max_results: int = 50,
        published_after: Optional[datetime] = None,
        region_code: str = "KR",
        video_duration: str = "short",
    ) -> List[Dict[str, Any]]:
        """
        Search for videos matching query.

        Args:
            query: Search query string
            max_results: Maximum number of results (max 50)
            published_after: Only return videos published after this date
            region_code: ISO 3166-1 alpha-2 country code
            video_duration: 'short' for < 4 min, 'medium', or 'long'

        Returns:
            List of video data dictionaries
        """
        try:
            search_params = {
                "part": "snippet",
                "q": query,
                "type": "video",
                "videoDuration": video_duration,
                "maxResults": min(max_results, 50),
                "regionCode": region_code,
                "order": "viewCount",
            }

            if published_after:
                search_params["publishedAfter"] = published_after.isoformat() + "Z"

            request = self.service.search().list(**search_params)
            response = request.execute()
            self._track_quota(100)  # search.list costs 100 units

            video_ids = [item["id"]["videoId"] for item in response.get("items", [])]

            if not video_ids:
                return []

            return await self.get_video_details(video_ids)

        except HttpError as e:
            logger.error("YouTube API search error", error=str(e), query=query)
            raise

    async def get_trending_videos(
        self,
        region_code: str = "KR",
        category_id: Optional[str] = None,
        max_results: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Get trending/popular videos.

        Args:
            region_code: ISO 3166-1 alpha-2 country code
            category_id: YouTube video category ID
            max_results: Maximum number of results

        Returns:
            List of video data dictionaries
        """
        try:
            params = {
                "part": "snippet,contentDetails,statistics",
                "chart": "mostPopular",
                "regionCode": region_code,
                "maxResults": min(max_results, 50),
            }

            if category_id:
                params["videoCategoryId"] = category_id

            request = self.service.videos().list(**params)
            response = request.execute()
            self._track_quota(1)  # videos.list costs 1 unit

            return self._parse_video_response(response.get("items", []))

        except HttpError as e:
            logger.error("YouTube API trending error", error=str(e))
            raise

    async def get_video_details(self, video_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Get detailed information for specific videos.

        Args:
            video_ids: List of YouTube video IDs

        Returns:
            List of video data dictionaries
        """
        if not video_ids:
            return []

        try:
            # API allows max 50 videos per request
            all_videos = []
            for i in range(0, len(video_ids), 50):
                batch = video_ids[i : i + 50]
                request = self.service.videos().list(
                    part="snippet,contentDetails,statistics",
                    id=",".join(batch),
                )
                response = request.execute()
                self._track_quota(1)  # videos.list costs 1 unit

                all_videos.extend(self._parse_video_response(response.get("items", [])))

            return all_videos

        except HttpError as e:
            logger.error("YouTube API video details error", error=str(e))
            raise

    async def get_channel_videos(
        self,
        channel_id: str,
        max_results: int = 50,
        published_after: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get videos from a specific channel.

        Args:
            channel_id: YouTube channel ID
            max_results: Maximum number of results
            published_after: Only return videos published after this date

        Returns:
            List of video data dictionaries
        """
        try:
            search_params = {
                "part": "snippet",
                "channelId": channel_id,
                "type": "video",
                "order": "date",
                "maxResults": min(max_results, 50),
            }

            if published_after:
                search_params["publishedAfter"] = published_after.isoformat() + "Z"

            request = self.service.search().list(**search_params)
            response = request.execute()
            self._track_quota(100)

            video_ids = [item["id"]["videoId"] for item in response.get("items", [])]

            if not video_ids:
                return []

            return await self.get_video_details(video_ids)

        except HttpError as e:
            logger.error("YouTube API channel videos error", error=str(e), channel_id=channel_id)
            raise

    async def get_channel_info(self, channel_id: str) -> Optional[Dict[str, Any]]:
        """
        Get channel information.

        Args:
            channel_id: YouTube channel ID

        Returns:
            Channel data dictionary or None
        """
        try:
            request = self.service.channels().list(
                part="snippet,statistics",
                id=channel_id,
            )
            response = request.execute()
            self._track_quota(1)

            items = response.get("items", [])
            if not items:
                return None

            item = items[0]
            return {
                "channel_id": item["id"],
                "name": item["snippet"]["title"],
                "description": item["snippet"].get("description", ""),
                "subscriber_count": int(item["statistics"].get("subscriberCount", 0)),
                "video_count": int(item["statistics"].get("videoCount", 0)),
                "view_count": int(item["statistics"].get("viewCount", 0)),
            }

        except HttpError as e:
            logger.error("YouTube API channel info error", error=str(e), channel_id=channel_id)
            raise

    def _parse_video_response(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Parse video response items into standardized format."""
        videos = []
        for item in items:
            snippet = item.get("snippet", {})
            statistics = item.get("statistics", {})
            content_details = item.get("contentDetails", {})

            duration = self.parse_duration(content_details.get("duration", "PT0S"))

            # Filter for Shorts (60 seconds or less)
            if duration > settings.shorts_max_duration:
                continue

            videos.append({
                "video_id": item["id"],
                "title": snippet.get("title", ""),
                "description": snippet.get("description", ""),
                "channel_id": snippet.get("channelId", ""),
                "channel_title": snippet.get("channelTitle", ""),
                "published_at": self.parse_datetime(snippet.get("publishedAt", "")),
                "tags": snippet.get("tags", []),
                "duration": duration,
                "view_count": int(statistics.get("viewCount", 0)),
                "like_count": int(statistics.get("likeCount", 0)),
                "comment_count": int(statistics.get("commentCount", 0)),
            })

        return videos

    def is_shorts(self, video: Dict[str, Any]) -> bool:
        """Check if video is a YouTube Short."""
        duration = video.get("duration", 0)
        title = video.get("title", "").lower()
        tags = [t.lower() for t in video.get("tags", [])]

        if duration <= settings.shorts_max_duration:
            return True
        if "#shorts" in title or "shorts" in tags:
            return True
        return False
