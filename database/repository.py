from datetime import datetime, timedelta
from typing import List, Optional, Sequence

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.models import Category, Channel, Video, VideoSnapshot, TrendReport


class CategoryRepository:
    """Repository for Category CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, name: str, keywords: List[str], target_channels: List[str] = None, is_active: bool = True) -> Category:
        category = Category(
            name=name,
            keywords=keywords,
            target_channels=target_channels or [],
            is_active=is_active,
        )
        self.session.add(category)
        await self.session.flush()
        return category

    async def get_by_id(self, category_id: int) -> Optional[Category]:
        result = await self.session.execute(
            select(Category).where(Category.id == category_id)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Category]:
        result = await self.session.execute(
            select(Category).where(Category.name == name)
        )
        return result.scalar_one_or_none()

    async def get_all_active(self) -> Sequence[Category]:
        result = await self.session.execute(
            select(Category).where(Category.is_active == True).order_by(Category.name)
        )
        return result.scalars().all()

    async def get_all(self) -> Sequence[Category]:
        result = await self.session.execute(select(Category).order_by(Category.name))
        return result.scalars().all()


class ChannelRepository:
    """Repository for Channel CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_or_update(
        self,
        channel_id: str,
        name: str,
        subscriber_count: Optional[int] = None,
        category_id: Optional[int] = None,
    ) -> Channel:
        result = await self.session.execute(
            select(Channel).where(Channel.channel_id == channel_id)
        )
        channel = result.scalar_one_or_none()

        if channel:
            channel.name = name
            channel.subscriber_count = subscriber_count or channel.subscriber_count
            channel.category_id = category_id or channel.category_id
            channel.last_checked_at = datetime.utcnow()
        else:
            channel = Channel(
                channel_id=channel_id,
                name=name,
                subscriber_count=subscriber_count,
                category_id=category_id,
                last_checked_at=datetime.utcnow(),
            )
            self.session.add(channel)

        await self.session.flush()
        return channel

    async def get_by_channel_id(self, channel_id: str) -> Optional[Channel]:
        result = await self.session.execute(
            select(Channel).where(Channel.channel_id == channel_id)
        )
        return result.scalar_one_or_none()


class VideoRepository:
    """Repository for Video CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_or_update(
        self,
        video_id: str,
        youtube_channel_id: str,
        title: str,
        published_at: datetime,
        category_id: Optional[int] = None,
        channel_id: Optional[int] = None,
        description: Optional[str] = None,
        tags: Optional[List[str]] = None,
        duration: Optional[int] = None,
        view_count: int = 0,
        like_count: int = 0,
        comment_count: int = 0,
        viral_score: Optional[float] = None,
        viral_grade: Optional[str] = None,
        exposure_score: Optional[float] = None,
        exposure_grade: Optional[str] = None,
    ) -> Video:
        result = await self.session.execute(
            select(Video).where(Video.video_id == video_id)
        )
        video = result.scalar_one_or_none()

        if video:
            video.view_count = view_count
            video.like_count = like_count
            video.comment_count = comment_count
            if viral_score is not None:
                video.viral_score = viral_score
            if viral_grade is not None:
                video.viral_grade = viral_grade
            if exposure_score is not None:
                video.exposure_score = exposure_score
            if exposure_grade is not None:
                video.exposure_grade = exposure_grade
        else:
            video = Video(
                video_id=video_id,
                youtube_channel_id=youtube_channel_id,
                title=title,
                published_at=published_at,
                category_id=category_id,
                channel_id=channel_id,
                description=description,
                tags=tags or [],
                duration=duration,
                view_count=view_count,
                like_count=like_count,
                comment_count=comment_count,
                viral_score=viral_score,
                viral_grade=viral_grade,
                exposure_score=exposure_score,
                exposure_grade=exposure_grade,
            )
            self.session.add(video)

        await self.session.flush()
        return video

    async def get_by_video_id(self, video_id: str) -> Optional[Video]:
        result = await self.session.execute(
            select(Video)
            .options(selectinload(Video.snapshots), selectinload(Video.channel))
            .where(Video.video_id == video_id)
        )
        return result.scalar_one_or_none()

    async def get_top_by_category(
        self, category_id: int, limit: int = 10, days: int = 7
    ) -> Sequence[Video]:
        since = datetime.utcnow() - timedelta(days=days)
        result = await self.session.execute(
            select(Video)
            .where(Video.category_id == category_id)
            .where(Video.published_at >= since)
            .order_by(desc(Video.viral_score))
            .limit(limit)
        )
        return result.scalars().all()

    async def get_recent_by_category(
        self, category_id: int, limit: int = 50, hours: int = 24
    ) -> Sequence[Video]:
        since = datetime.utcnow() - timedelta(hours=hours)
        result = await self.session.execute(
            select(Video)
            .where(Video.category_id == category_id)
            .where(Video.published_at >= since)
            .order_by(desc(Video.published_at))
            .limit(limit)
        )
        return result.scalars().all()

    async def get_viral_videos(
        self, min_score: float = 80.0, limit: int = 20
    ) -> Sequence[Video]:
        result = await self.session.execute(
            select(Video)
            .where(Video.viral_score >= min_score)
            .order_by(desc(Video.viral_score))
            .limit(limit)
        )
        return result.scalars().all()


class VideoSnapshotRepository:
    """Repository for VideoSnapshot CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        video_id: int,
        view_count: int,
        like_count: int,
        comment_count: int,
        viral_score: Optional[float] = None,
    ) -> VideoSnapshot:
        snapshot = VideoSnapshot(
            video_id=video_id,
            view_count=view_count,
            like_count=like_count,
            comment_count=comment_count,
            viral_score=viral_score,
        )
        self.session.add(snapshot)
        await self.session.flush()
        return snapshot

    async def get_history(
        self, video_id: int, limit: int = 100
    ) -> Sequence[VideoSnapshot]:
        result = await self.session.execute(
            select(VideoSnapshot)
            .where(VideoSnapshot.video_id == video_id)
            .order_by(desc(VideoSnapshot.snapshot_at))
            .limit(limit)
        )
        return result.scalars().all()


class TrendReportRepository:
    """Repository for TrendReport CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        category_id: int,
        report_date: datetime,
        top_videos: Optional[dict] = None,
        patterns: Optional[dict] = None,
        ai_insights: Optional[str] = None,
        content_ideas: Optional[dict] = None,
    ) -> TrendReport:
        report = TrendReport(
            category_id=category_id,
            report_date=report_date,
            top_videos=top_videos,
            patterns=patterns,
            ai_insights=ai_insights,
            content_ideas=content_ideas,
        )
        self.session.add(report)
        await self.session.flush()
        return report

    async def get_latest(self, category_id: int) -> Optional[TrendReport]:
        result = await self.session.execute(
            select(TrendReport)
            .where(TrendReport.category_id == category_id)
            .order_by(desc(TrendReport.report_date))
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_by_date(
        self, category_id: int, report_date: datetime
    ) -> Optional[TrendReport]:
        result = await self.session.execute(
            select(TrendReport)
            .where(TrendReport.category_id == category_id)
            .where(TrendReport.report_date == report_date)
        )
        return result.scalar_one_or_none()
