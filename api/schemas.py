from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# Discovery Filters Schema
class DiscoveryFilters(BaseModel):
    """Filters for targeted video discovery."""
    min_subscribers: Optional[int] = Field(None, description="최소 구독자 수")
    max_subscribers: Optional[int] = Field(None, description="최대 구독자 수")
    min_views: Optional[int] = Field(None, description="최소 조회수")
    max_views: Optional[int] = Field(None, description="최대 조회수")
    min_likes: Optional[int] = Field(None, description="최소 좋아요 수")
    min_engagement_rate: Optional[float] = Field(None, description="최소 참여율 (%)")
    max_days_old: Optional[int] = Field(None, description="업로드 후 최대 일수")
    max_duration_seconds: Optional[int] = Field(60, description="최대 영상 길이 (초)")

    class Config:
        extra = "ignore"


# Category Schemas
class CategoryBase(BaseModel):
    name: str
    keywords: List[str] = []
    target_channels: List[str] = []
    is_active: bool = True
    region_code: str = "KR"
    discovery_filters: Optional[DiscoveryFilters] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    keywords: Optional[List[str]] = None
    target_channels: Optional[List[str]] = None
    is_active: Optional[bool] = None
    region_code: Optional[str] = None
    discovery_filters: Optional[DiscoveryFilters] = None


class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Video Schemas
class VideoBase(BaseModel):
    video_id: str
    title: str
    youtube_channel_id: str


class VideoResponse(VideoBase):
    id: int
    category_id: Optional[int] = None
    description: Optional[str] = None
    tags: List[str] = []
    duration: Optional[int] = None
    view_count: int = 0
    like_count: int = 0
    comment_count: int = 0
    published_at: datetime
    collected_at: datetime
    viral_score: Optional[float] = None
    viral_grade: Optional[str] = None
    url: str = ""

    class Config:
        from_attributes = True

    @classmethod
    def from_orm_with_url(cls, obj):
        data = {
            "id": obj.id,
            "video_id": obj.video_id,
            "title": obj.title,
            "youtube_channel_id": obj.youtube_channel_id,
            "category_id": obj.category_id,
            "description": obj.description,
            "tags": obj.tags or [],
            "duration": obj.duration,
            "view_count": obj.view_count,
            "like_count": obj.like_count,
            "comment_count": obj.comment_count,
            "published_at": obj.published_at,
            "collected_at": obj.collected_at,
            "viral_score": float(obj.viral_score) if obj.viral_score else None,
            "viral_grade": obj.viral_grade,
            "url": f"https://youtube.com/shorts/{obj.video_id}",
        }
        return cls(**data)


class VideoDetailResponse(VideoResponse):
    views_per_hour: float = 0.0
    hours_since_upload: float = 0.0
    engagement_rate: float = 0.0
    channel_name: Optional[str] = None


# Trend Schemas
class TrendVideoItem(BaseModel):
    video_id: str
    title: str
    channel_name: Optional[str] = None
    view_count: int
    viral_score: Optional[float] = None
    viral_grade: Optional[str] = None
    hours_since_upload: float
    views_per_hour: float
    engagement_rate: float
    url: str


class TrendResponse(BaseModel):
    category: str
    category_id: int
    generated_at: datetime
    videos: List[TrendVideoItem]
    total_count: int


# Snapshot Schemas
class SnapshotResponse(BaseModel):
    id: int
    view_count: int
    like_count: int
    comment_count: int
    viral_score: Optional[float] = None
    snapshot_at: datetime

    class Config:
        from_attributes = True


class VideoHistoryResponse(BaseModel):
    video_id: str
    title: str
    snapshots: List[SnapshotResponse]


# Idea Schemas
class ContentIdea(BaseModel):
    id: int = 0
    title: str
    hook: str
    script_outline: str = Field(alias="outline")
    reference_videos: List[str] = []
    estimated_potential: str
    patterns_used: List[str] = []

    class Config:
        populate_by_name = True


class IdeasResponse(BaseModel):
    category: str
    category_id: int
    generated_at: datetime
    ideas: List[ContentIdea]


# Report Schemas
class PatternAnalysis(BaseModel):
    title_patterns: Optional[Dict[str, Any]] = None
    optimal_timing: Optional[Dict[str, Any]] = None
    duration_analysis: Optional[Dict[str, Any]] = None


class ReportResponse(BaseModel):
    id: int
    category: str
    category_id: int
    report_date: datetime
    top_videos: Optional[Dict[str, Any]] = None
    patterns: Optional[Dict[str, Any]] = None
    ai_insights: Optional[str] = None
    content_ideas: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Webhook Schemas
class WebhookTriggerRequest(BaseModel):
    event_type: str = Field(..., description="Event type: viral_detected, daily_report, ideas_generated")
    category_id: Optional[int] = None
    data: Optional[Dict[str, Any]] = None


class WebhookTriggerResponse(BaseModel):
    success: bool
    message: str
    event_type: str
    timestamp: datetime


# Health Check
class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
    database: str
    redis: str
