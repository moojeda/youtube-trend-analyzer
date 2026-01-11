from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, nulls_last
from pydantic import BaseModel

from api.schemas import VideoDetailResponse, VideoHistoryResponse, SnapshotResponse
from database.connection import get_db
from database.repository import VideoRepository, VideoSnapshotRepository
from database.models import Video

router = APIRouter()


class StatsResponse(BaseModel):
    total_videos: int
    avg_viral_score: float
    grade_distribution: dict
    category_stats: list


@router.get("/stats")
async def get_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get dashboard statistics."""
    from sqlalchemy import func

    try:
        # Total videos
        total_result = await db.execute(select(func.count(Video.id)))
        total_videos = total_result.scalar() or 0

        # Average viral score
        avg_result = await db.execute(
            select(func.avg(Video.viral_score)).where(Video.viral_score.isnot(None))
        )
        avg_viral_score = avg_result.scalar() or 0

        # Grade distribution
        grade_query = await db.execute(
            select(Video.viral_grade, func.count(Video.id))
            .where(Video.viral_grade.isnot(None))
            .group_by(Video.viral_grade)
        )
        grade_distribution = {row[0]: row[1] for row in grade_query.fetchall()}

        # Category stats
        category_query = await db.execute(
            select(Video.category_id, func.count(Video.id))
            .group_by(Video.category_id)
        )
        category_stats = [
            {"category_id": row[0], "count": row[1]}
            for row in category_query.fetchall()
        ]

        return {
            "total_videos": total_videos,
            "avg_viral_score": round(float(avg_viral_score), 2),
            "grade_distribution": grade_distribution,
            "category_stats": category_stats,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class VideoListItem(BaseModel):
    id: int
    video_id: str
    title: str
    channel_id: Optional[str] = None
    channel_title: Optional[str] = None
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    published_at: Optional[str] = None
    duration_seconds: Optional[int] = None
    view_count: int = 0
    like_count: int = 0
    comment_count: int = 0
    subscriber_count: Optional[int] = None
    viral_score: Optional[float] = None
    viral_grade: Optional[str] = None
    engagement_rate: Optional[float] = None
    views_per_hour: Optional[float] = None
    category_id: Optional[int] = None
    collected_at: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedVideos(BaseModel):
    items: List[VideoListItem]
    total: int
    page: int
    size: int
    pages: int


@router.get("/videos")
async def list_videos(
    category_id: Optional[int] = Query(None),
    min_score: Optional[float] = Query(None),
    grade: Optional[str] = Query(None),
    sort_by: str = Query("view_count", description="Sort field: view_count, like_count, comment_count, viral_score, collected_at"),
    sort_order: str = Query("desc", description="Sort order: asc, desc"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List videos with filtering and pagination."""
    from sqlalchemy.orm import selectinload
    from sqlalchemy import func
    from datetime import datetime as dt

    try:
        query = select(Video).options(selectinload(Video.channel))

        if category_id:
            query = query.where(Video.category_id == category_id)
        if min_score:
            query = query.where(Video.viral_score >= min_score)
        if grade:
            query = query.where(Video.viral_grade == grade)

        # Count total
        count_query = select(func.count(Video.id))
        if category_id:
            count_query = count_query.where(Video.category_id == category_id)
        if min_score:
            count_query = count_query.where(Video.viral_score >= min_score)
        if grade:
            count_query = count_query.where(Video.viral_grade == grade)

        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # Apply sorting
        sort_column_map = {
            "view_count": Video.view_count,
            "like_count": Video.like_count,
            "comment_count": Video.comment_count,
            "viral_score": Video.viral_score,
            "collected_at": Video.collected_at,
        }
        sort_column = sort_column_map.get(sort_by, Video.view_count)

        if sort_order == "asc":
            query = query.order_by(nulls_last(sort_column.asc()))
        else:
            query = query.order_by(nulls_last(sort_column.desc()))

        # Get paginated results
        query = query.offset((page - 1) * size).limit(size)
        result = await db.execute(query)
        videos = result.scalars().all()

        items = []
        for v in videos:
            try:
                if v.published_at:
                    delta = dt.utcnow() - v.published_at.replace(tzinfo=None)
                    hours = delta.total_seconds() / 3600
                else:
                    hours = 1
                vph = v.view_count / hours if hours > 0 else 0
            except Exception:
                hours = 1
                vph = 0

            channel_name = None
            subscriber_count = None
            try:
                if v.channel:
                    channel_name = v.channel.name
                    subscriber_count = v.channel.subscriber_count
            except Exception:
                pass

            items.append(VideoListItem(
                id=v.id,
                video_id=v.video_id,
                title=v.title,
                channel_id=v.youtube_channel_id,
                channel_title=channel_name,
                description=v.description,
                thumbnail_url=f"https://img.youtube.com/vi/{v.video_id}/mqdefault.jpg",
                published_at=v.published_at.isoformat() if v.published_at else None,
                duration_seconds=v.duration,
                view_count=v.view_count,
                like_count=v.like_count,
                comment_count=v.comment_count,
                subscriber_count=subscriber_count,
                viral_score=float(v.viral_score) if v.viral_score else None,
                viral_grade=v.viral_grade,
                engagement_rate=None,
                views_per_hour=round(vph, 1),
                category_id=v.category_id,
                collected_at=v.collected_at.isoformat() if v.collected_at else "",
                created_at=v.collected_at.isoformat() if v.collected_at else "",
                updated_at=v.collected_at.isoformat() if v.collected_at else "",
            ))

        pages = (total + size - 1) // size if total > 0 else 1

        return PaginatedVideos(
            items=items,
            total=total,
            page=page,
            size=size,
            pages=pages,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/videos/{video_id}", response_model=VideoDetailResponse)
async def get_video(
    video_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get video details by YouTube video ID."""
    repo = VideoRepository(db)
    video = await repo.get_by_video_id(video_id)

    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    hours = video.hours_since_upload
    views_per_hour = video.view_count / hours if hours > 0 else 0

    return VideoDetailResponse(
        id=video.id,
        video_id=video.video_id,
        title=video.title,
        youtube_channel_id=video.youtube_channel_id,
        category_id=video.category_id,
        description=video.description,
        tags=video.tags or [],
        duration=video.duration,
        view_count=video.view_count,
        like_count=video.like_count,
        comment_count=video.comment_count,
        published_at=video.published_at,
        collected_at=video.collected_at,
        viral_score=float(video.viral_score) if video.viral_score else None,
        viral_grade=video.viral_grade,
        url=video.url,
        views_per_hour=round(views_per_hour, 1),
        hours_since_upload=round(hours, 1),
        engagement_rate=round(video.engagement_rate, 5),
        channel_name=video.channel.name if video.channel else None,
    )


@router.get("/videos/{video_id}/history", response_model=VideoHistoryResponse)
async def get_video_history(
    video_id: str,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """Get video metrics history (snapshots)."""
    video_repo = VideoRepository(db)
    snapshot_repo = VideoSnapshotRepository(db)

    video = await video_repo.get_by_video_id(video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    snapshots = await snapshot_repo.get_history(video.id, limit=limit)

    return VideoHistoryResponse(
        video_id=video.video_id,
        title=video.title,
        snapshots=[
            SnapshotResponse(
                id=s.id,
                view_count=s.view_count,
                like_count=s.like_count,
                comment_count=s.comment_count,
                viral_score=float(s.viral_score) if s.viral_score else None,
                snapshot_at=s.snapshot_at,
            )
            for s in snapshots
        ],
    )
