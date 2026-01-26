import json
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    TypeDecorator,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class JSONEncodedList(TypeDecorator):
    """Store a list as JSON-encoded text (SQLite compatible)."""

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return "[]"
        return json.dumps(value, ensure_ascii=False)

    def process_result_value(self, value, dialect):
        if value is None:
            return []
        return json.loads(value)


class JSONEncodedDict(TypeDecorator):
    """Store a dict as JSON-encoded text (SQLite compatible)."""

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return json.dumps(value, ensure_ascii=False)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return json.loads(value)


class Base(DeclarativeBase):
    """Base class for all models."""

    pass


class Category(Base):
    """Category/field for trend analysis."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    keywords: Mapped[List[str]] = mapped_column(JSONEncodedList, default=list)
    target_channels: Mapped[List[str]] = mapped_column(JSONEncodedList, default=list)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    region_code: Mapped[str] = mapped_column(String(2), default="KR")  # ISO 3166-1 alpha-2
    # Discovery filters for targeted video collection
    discovery_filters: Mapped[Optional[dict]] = mapped_column(JSONEncodedDict, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    videos: Mapped[List["Video"]] = relationship("Video", back_populates="category")
    channels: Mapped[List["Channel"]] = relationship("Channel", back_populates="category")
    trend_reports: Mapped[List["TrendReport"]] = relationship(
        "TrendReport", back_populates="category"
    )

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}')>"


class Channel(Base):
    """YouTube channel being tracked."""

    __tablename__ = "channels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    channel_id: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    subscriber_count: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    category_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True
    )
    last_checked_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    category: Mapped[Optional["Category"]] = relationship("Category", back_populates="channels")
    videos: Mapped[List["Video"]] = relationship("Video", back_populates="channel")

    __table_args__ = (Index("ix_channels_channel_id", "channel_id"),)

    def __repr__(self) -> str:
        return f"<Channel(id={self.id}, channel_id='{self.channel_id}', name='{self.name}')>"


class Video(Base):
    """Collected YouTube Shorts video."""

    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    category_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True
    )
    channel_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("channels.id", ondelete="SET NULL"), nullable=True
    )
    youtube_channel_id: Mapped[str] = mapped_column(String(30), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[List[str]] = mapped_column(JSONEncodedList, default=list)
    duration: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # seconds
    view_count: Mapped[int] = mapped_column(BigInteger, default=0)
    like_count: Mapped[int] = mapped_column(Integer, default=0)
    comment_count: Mapped[int] = mapped_column(Integer, default=0)
    published_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    collected_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    viral_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    viral_grade: Mapped[Optional[str]] = mapped_column(String(1), nullable=True)  # S/A/B/C/D
    exposure_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 노출확률 점수
    exposure_grade: Mapped[Optional[str]] = mapped_column(String(1), nullable=True)  # S/A/B/C/D

    # Niche tagging fields
    niche_format: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # 썰, 정보, 리뷰, 브이로그...
    niche_topic: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)   # 연애, 재테크, 건강, IT...
    niche_target: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # MZ, 시니어, 주부, 직장인...
    niche_tagged_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    category: Mapped[Optional["Category"]] = relationship("Category", back_populates="videos")
    channel: Mapped[Optional["Channel"]] = relationship("Channel", back_populates="videos")
    snapshots: Mapped[List["VideoSnapshot"]] = relationship(
        "VideoSnapshot", back_populates="video", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_videos_video_id", "video_id"),
        Index("ix_videos_category_id", "category_id"),
        Index("ix_videos_published_at", "published_at"),
        Index("ix_videos_viral_score", "viral_score"),
        Index("ix_videos_exposure_score", "exposure_score"),
    )

    @property
    def url(self) -> str:
        return f"https://youtube.com/shorts/{self.video_id}"

    @property
    def hours_since_upload(self) -> float:
        delta = datetime.utcnow() - self.published_at.replace(tzinfo=None)
        return delta.total_seconds() / 3600

    @property
    def views_per_hour(self) -> float:
        hours = self.hours_since_upload
        if hours <= 0:
            return 0.0
        return self.view_count / hours

    @property
    def engagement_rate(self) -> float:
        if self.view_count <= 0:
            return 0.0
        return (self.like_count + self.comment_count) / self.view_count

    def __repr__(self) -> str:
        return f"<Video(id={self.id}, video_id='{self.video_id}', title='{self.title[:30]}...')>"


class VideoSnapshot(Base):
    """Time-series snapshot of video metrics."""

    __tablename__ = "video_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False
    )
    view_count: Mapped[int] = mapped_column(BigInteger, default=0)
    like_count: Mapped[int] = mapped_column(Integer, default=0)
    comment_count: Mapped[int] = mapped_column(Integer, default=0)
    viral_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    snapshot_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    video: Mapped["Video"] = relationship("Video", back_populates="snapshots")

    __table_args__ = (
        Index("ix_video_snapshots_video_id", "video_id"),
        Index("ix_video_snapshots_snapshot_at", "snapshot_at"),
    )

    def __repr__(self) -> str:
        return f"<VideoSnapshot(id={self.id}, video_id={self.video_id}, views={self.view_count})>"


class TrendReport(Base):
    """Daily trend analysis report."""

    __tablename__ = "trend_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False
    )
    report_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    top_videos: Mapped[Optional[dict]] = mapped_column(JSONEncodedDict, nullable=True)
    patterns: Mapped[Optional[dict]] = mapped_column(JSONEncodedDict, nullable=True)
    ai_insights: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content_ideas: Mapped[Optional[dict]] = mapped_column(JSONEncodedDict, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # Relationships
    category: Mapped["Category"] = relationship("Category", back_populates="trend_reports")

    __table_args__ = (
        Index("ix_trend_reports_category_id", "category_id"),
        Index("ix_trend_reports_report_date", "report_date"),
    )

    def __repr__(self) -> str:
        return f"<TrendReport(id={self.id}, category_id={self.category_id}, date={self.report_date})>"
