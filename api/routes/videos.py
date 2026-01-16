from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, nulls_last, and_, delete
from pydantic import BaseModel

from api.schemas import VideoDetailResponse, VideoHistoryResponse, SnapshotResponse
from database.connection import get_db
from database.repository import VideoRepository, VideoSnapshotRepository
from database.models import Video, VideoSnapshot, Channel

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
    exposure_score: Optional[float] = None
    exposure_grade: Optional[str] = None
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
    min_score: Optional[float] = Query(None, description="Minimum viral score"),
    grade: Optional[str] = Query(None, description="Viral grade filter (S/A/B/C/D)"),
    # 노출확률 필터
    min_exposure: Optional[float] = Query(None, description="Minimum exposure score"),
    exposure_grade: Optional[str] = Query(None, description="Exposure grade filter (S/A/B/C/D)"),
    # 채널 필터
    min_subscribers: Optional[int] = Query(None, description="Minimum subscriber count"),
    max_subscribers: Optional[int] = Query(None, description="Maximum subscriber count"),
    # 조회수 필터
    min_views: Optional[int] = Query(None, description="Minimum view count"),
    max_views: Optional[int] = Query(None, description="Maximum view count"),
    # 기간 필터
    days: Optional[int] = Query(None, description="Filter videos from last N days"),
    published_after: Optional[str] = Query(None, description="Filter videos published after (ISO format)"),
    published_before: Optional[str] = Query(None, description="Filter videos published before (ISO format)"),
    # 정렬
    sort_by: str = Query("view_count", description="Sort field: view_count, like_count, comment_count, viral_score, exposure_score, collected_at, published_at, subscriber_count, subscriber_ratio"),
    sort_order: str = Query("desc", description="Sort order: asc, desc"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List videos with advanced filtering and pagination."""
    from sqlalchemy.orm import selectinload
    from sqlalchemy import func
    from datetime import datetime as dt

    try:
        query = select(Video).options(selectinload(Video.channel))
        filters = []

        # 기본 필터
        if category_id:
            filters.append(Video.category_id == category_id)
        if min_score:
            filters.append(Video.viral_score >= min_score)
        if grade:
            filters.append(Video.viral_grade == grade)

        # 노출확률 필터
        if min_exposure:
            filters.append(Video.exposure_score >= min_exposure)
        if exposure_grade:
            filters.append(Video.exposure_grade == exposure_grade)

        # 조회수 필터
        if min_views:
            filters.append(Video.view_count >= min_views)
        if max_views:
            filters.append(Video.view_count <= max_views)

        # 기간 필터
        if days:
            since = dt.utcnow() - timedelta(days=days)
            filters.append(Video.published_at >= since)
        if published_after:
            try:
                after_dt = dt.fromisoformat(published_after.replace('Z', '+00:00'))
                filters.append(Video.published_at >= after_dt)
            except ValueError:
                pass
        if published_before:
            try:
                before_dt = dt.fromisoformat(published_before.replace('Z', '+00:00'))
                filters.append(Video.published_at <= before_dt)
            except ValueError:
                pass

        # 구독자 필터 또는 정렬 시 채널 조인 필요
        needs_channel_join = (
            min_subscribers or max_subscribers or
            sort_by in ("subscriber_count", "subscriber_ratio")
        )
        if needs_channel_join:
            query = query.join(Channel, Video.channel_id == Channel.id, isouter=True)
            if min_subscribers:
                filters.append(Channel.subscriber_count >= min_subscribers)
            if max_subscribers:
                filters.append(Channel.subscriber_count <= max_subscribers)

        # 필터 적용
        if filters:
            query = query.where(and_(*filters))

        # Count total
        count_query = select(func.count(Video.id))
        if needs_channel_join:
            count_query = count_query.join(Channel, Video.channel_id == Channel.id, isouter=True)
        if filters:
            count_query = count_query.where(and_(*filters))

        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # Apply sorting
        sort_column_map = {
            "view_count": Video.view_count,
            "like_count": Video.like_count,
            "comment_count": Video.comment_count,
            "viral_score": Video.viral_score,
            "exposure_score": Video.exposure_score,
            "collected_at": Video.collected_at,
            "published_at": Video.published_at,
            "subscriber_count": Channel.subscriber_count,
        }

        # 특수 정렬: subscriber_ratio (조회수 / 구독자)
        if sort_by == "subscriber_ratio":
            # 구독자 대비 조회수 비율로 정렬 (구독자 0인 경우 제외)
            ratio_expr = (Video.view_count * 100.0 / func.nullif(Channel.subscriber_count, 0))
            if sort_order == "asc":
                query = query.order_by(nulls_last(ratio_expr.asc()))
            else:
                query = query.order_by(nulls_last(ratio_expr.desc()))
        else:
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
                exposure_score=float(v.exposure_score) if v.exposure_score else None,
                exposure_grade=v.exposure_grade,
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


# ==================== 영상 삭제 API ====================

class DeleteByIdsRequest(BaseModel):
    video_ids: List[int]


class DeleteByConditionRequest(BaseModel):
    category_id: Optional[int] = None
    min_subscribers: Optional[int] = None
    max_subscribers: Optional[int] = None
    min_views: Optional[int] = None
    max_views: Optional[int] = None
    days_old: Optional[int] = None  # N일보다 오래된 영상 삭제


class DeleteResponse(BaseModel):
    success: bool
    deleted_count: int
    message: str


@router.delete("/videos/all", response_model=DeleteResponse)
async def delete_all_videos(
    db: AsyncSession = Depends(get_db),
):
    """Delete all videos and their snapshots."""
    try:
        # 스냅샷 먼저 삭제
        await db.execute(delete(VideoSnapshot))
        # 영상 삭제
        result = await db.execute(delete(Video))
        await db.commit()

        return DeleteResponse(
            success=True,
            deleted_count=result.rowcount,
            message=f"전체 {result.rowcount}개 영상이 삭제되었습니다",
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/videos/by-category/{category_id}", response_model=DeleteResponse)
async def delete_videos_by_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete all videos in a specific category."""
    try:
        # 해당 카테고리 영상 ID 조회
        video_ids_result = await db.execute(
            select(Video.id).where(Video.category_id == category_id)
        )
        video_ids = [row[0] for row in video_ids_result.fetchall()]

        if not video_ids:
            return DeleteResponse(
                success=True,
                deleted_count=0,
                message="삭제할 영상이 없습니다",
            )

        # 스냅샷 삭제
        await db.execute(
            delete(VideoSnapshot).where(VideoSnapshot.video_id.in_(video_ids))
        )
        # 영상 삭제
        result = await db.execute(
            delete(Video).where(Video.category_id == category_id)
        )
        await db.commit()

        return DeleteResponse(
            success=True,
            deleted_count=result.rowcount,
            message=f"카테고리 {category_id}의 {result.rowcount}개 영상이 삭제되었습니다",
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/videos/delete-by-ids", response_model=DeleteResponse)
async def delete_videos_by_ids(
    request: DeleteByIdsRequest,
    db: AsyncSession = Depends(get_db),
):
    """Delete specific videos by their IDs."""
    try:
        if not request.video_ids:
            return DeleteResponse(
                success=True,
                deleted_count=0,
                message="삭제할 영상이 없습니다",
            )

        # 스냅샷 삭제
        await db.execute(
            delete(VideoSnapshot).where(VideoSnapshot.video_id.in_(request.video_ids))
        )
        # 영상 삭제
        result = await db.execute(
            delete(Video).where(Video.id.in_(request.video_ids))
        )
        await db.commit()

        return DeleteResponse(
            success=True,
            deleted_count=result.rowcount,
            message=f"{result.rowcount}개 영상이 삭제되었습니다",
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/videos/delete-by-condition", response_model=DeleteResponse)
async def delete_videos_by_condition(
    request: DeleteByConditionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Delete videos matching specific conditions."""
    from datetime import datetime as dt

    try:
        # 조건에 맞는 영상 ID 조회
        query = select(Video.id)
        filters = []

        if request.category_id:
            filters.append(Video.category_id == request.category_id)

        if request.min_views:
            filters.append(Video.view_count >= request.min_views)

        if request.max_views:
            filters.append(Video.view_count <= request.max_views)

        if request.days_old:
            cutoff = dt.utcnow() - timedelta(days=request.days_old)
            filters.append(Video.published_at < cutoff)

        # 구독자 필터 (채널 조인 필요)
        if request.min_subscribers or request.max_subscribers:
            query = query.join(Channel, Video.channel_id == Channel.id, isouter=True)
            if request.min_subscribers:
                filters.append(Channel.subscriber_count >= request.min_subscribers)
            if request.max_subscribers:
                filters.append(Channel.subscriber_count <= request.max_subscribers)

        if not filters:
            return DeleteResponse(
                success=False,
                deleted_count=0,
                message="삭제 조건을 하나 이상 지정해주세요",
            )

        query = query.where(and_(*filters))
        video_ids_result = await db.execute(query)
        video_ids = [row[0] for row in video_ids_result.fetchall()]

        if not video_ids:
            return DeleteResponse(
                success=True,
                deleted_count=0,
                message="조건에 맞는 영상이 없습니다",
            )

        # 스냅샷 삭제
        await db.execute(
            delete(VideoSnapshot).where(VideoSnapshot.video_id.in_(video_ids))
        )
        # 영상 삭제
        result = await db.execute(
            delete(Video).where(Video.id.in_(video_ids))
        )
        await db.commit()

        return DeleteResponse(
            success=True,
            deleted_count=result.rowcount,
            message=f"조건에 맞는 {result.rowcount}개 영상이 삭제되었습니다",
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
