from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas import TrendResponse, TrendVideoItem, ReportResponse
from database.connection import get_db
from database.repository import VideoRepository, CategoryRepository, TrendReportRepository

router = APIRouter()


@router.get("/trends/{category_id}", response_model=TrendResponse)
async def get_category_trends(
    category_id: int,
    days: int = Query(default=7, ge=1, le=30),
    limit: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get trending videos for a category."""
    category_repo = CategoryRepository(db)
    video_repo = VideoRepository(db)

    category = await category_repo.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    videos = await video_repo.get_top_by_category(category_id, limit=limit, days=days)

    video_items = []
    for video in videos:
        hours = video.hours_since_upload
        views_per_hour = video.view_count / hours if hours > 0 else 0

        video_items.append(
            TrendVideoItem(
                video_id=video.video_id,
                title=video.title,
                channel_name=video.channel.name if video.channel else None,
                view_count=video.view_count,
                viral_score=float(video.viral_score) if video.viral_score else None,
                viral_grade=video.viral_grade,
                hours_since_upload=round(hours, 1),
                views_per_hour=round(views_per_hour, 1),
                engagement_rate=round(video.engagement_rate, 5),
                url=video.url,
            )
        )

    return TrendResponse(
        category=category.name,
        category_id=category.id,
        generated_at=datetime.utcnow(),
        videos=video_items,
        total_count=len(video_items),
    )


@router.get("/trends/{category_id}/top", response_model=TrendResponse)
async def get_top_trends(
    category_id: int,
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get top N trending videos for a category."""
    category_repo = CategoryRepository(db)
    video_repo = VideoRepository(db)

    category = await category_repo.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    videos = await video_repo.get_top_by_category(category_id, limit=limit)

    video_items = []
    for video in videos:
        hours = video.hours_since_upload
        views_per_hour = video.view_count / hours if hours > 0 else 0

        video_items.append(
            TrendVideoItem(
                video_id=video.video_id,
                title=video.title,
                channel_name=video.channel.name if video.channel else None,
                view_count=video.view_count,
                viral_score=float(video.viral_score) if video.viral_score else None,
                viral_grade=video.viral_grade,
                hours_since_upload=round(hours, 1),
                views_per_hour=round(views_per_hour, 1),
                engagement_rate=round(video.engagement_rate, 5),
                url=video.url,
            )
        )

    return TrendResponse(
        category=category.name,
        category_id=category.id,
        generated_at=datetime.utcnow(),
        videos=video_items,
        total_count=len(video_items),
    )


@router.get("/reports/{category_id}/latest", response_model=ReportResponse)
async def get_latest_report(
    category_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get latest trend analysis report for a category."""
    category_repo = CategoryRepository(db)
    report_repo = TrendReportRepository(db)

    category = await category_repo.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    report = await report_repo.get_latest(category_id)
    if not report:
        raise HTTPException(status_code=404, detail="No report found for this category")

    return ReportResponse(
        id=report.id,
        category=category.name,
        category_id=report.category_id,
        report_date=report.report_date,
        top_videos=report.top_videos,
        patterns=report.patterns,
        ai_insights=report.ai_insights,
        content_ideas=report.content_ideas,
        created_at=report.created_at,
    )
