from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from api.schemas import WebhookTriggerRequest, WebhookTriggerResponse
from database.connection import get_db
from database.models import Video
from services.notification_service import NotificationService
from services.trend_service import TrendService
from analyzers.viral_score import ViralScoreCalculator
import structlog

logger = structlog.get_logger()

router = APIRouter()


class CollectRequest(BaseModel):
    category_id: Optional[int] = None


@router.post("/webhooks/collect")
async def collect_videos(
    request: CollectRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Trigger video collection for a category or all categories."""
    service = TrendService(db)

    async def run_collection():
        try:
            if request.category_id:
                result = await service.collect_and_analyze_category(request.category_id)
            else:
                result = await service.collect_and_analyze_trending()
            await db.commit()
            return result
        except Exception as e:
            await db.rollback()
            raise e

    result = await run_collection()

    return {
        "success": True,
        "message": "Collection completed",
        "category_id": request.category_id,
        "result": result,
    }


@router.post("/webhooks/trigger", response_model=WebhookTriggerResponse)
async def trigger_webhook(
    request: WebhookTriggerRequest,
    db: AsyncSession = Depends(get_db),
):
    """Manually trigger a webhook event."""
    notification_service = NotificationService(db)

    valid_events = ["viral_detected", "daily_report", "ideas_generated"]
    if request.event_type not in valid_events:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid event type. Must be one of: {valid_events}",
        )

    try:
        success = await notification_service.send_webhook(
            event_type=request.event_type,
            category_id=request.category_id,
            data=request.data,
        )

        return WebhookTriggerResponse(
            success=success,
            message="Webhook triggered successfully" if success else "Webhook failed",
            event_type=request.event_type,
            timestamp=datetime.utcnow(),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to trigger webhook: {str(e)}",
        )


class RecalculateRequest(BaseModel):
    category_id: Optional[int] = None
    force: bool = False  # If True, recalculate even if score exists


@router.post("/webhooks/recalculate")
async def recalculate_viral_scores(
    request: RecalculateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Recalculate viral scores for videos."""
    calculator = ViralScoreCalculator(db)

    try:
        # Build query
        query = select(Video)
        if request.category_id:
            query = query.where(Video.category_id == request.category_id)
        if not request.force:
            query = query.where(Video.viral_score.is_(None))

        result = await db.execute(query)
        videos = result.scalars().all()

        logger.info(f"Recalculating viral scores for {len(videos)} videos")

        success_count = 0
        error_count = 0
        results = []

        for video in videos:
            try:
                score, grade = await calculator.analyze_video(video.video_id)
                success_count += 1
                results.append({
                    "video_id": video.video_id,
                    "title": video.title[:50] if video.title else "",
                    "score": score,
                    "grade": grade,
                })
            except Exception as e:
                error_count += 1
                logger.error(f"Failed to calculate score for {video.video_id}: {e}")

        await db.commit()

        return {
            "success": True,
            "message": f"Recalculated {success_count} videos, {error_count} errors",
            "total": len(videos),
            "success_count": success_count,
            "error_count": error_count,
            "top_results": sorted(results, key=lambda x: x["score"], reverse=True)[:10],
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
