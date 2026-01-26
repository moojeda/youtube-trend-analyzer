"""
API routes for niche exploration and tagging.
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from database.connection import get_db
from analyzers.niche_tagger import NicheTagger, FORMAT_OPTIONS, TOPIC_OPTIONS, TARGET_OPTIONS

router = APIRouter()


class NicheItem(BaseModel):
    format: str
    topic: str
    target: str
    niche_key: str
    video_count: int
    avg_views: int
    avg_viral_score: float
    small_channel_success_rate: float
    blue_ocean_score: float


class NicheStatsResponse(BaseModel):
    total_tagged: int
    total_niches: int
    niches: List[NicheItem]


class NicheTreeResponse(BaseModel):
    total_tagged: int
    total_niches: int
    tree: dict


class TaggingStatusResponse(BaseModel):
    total_videos: int
    tagged_videos: int
    untagged_videos: int
    tag_coverage: float


class TagVideosRequest(BaseModel):
    video_ids: Optional[List[str]] = None
    limit: int = 50


class TaggingResultItem(BaseModel):
    video_id: str
    format: Optional[str] = None
    topic: Optional[str] = None
    target: Optional[str] = None
    confidence: Optional[float] = None
    reason: Optional[str] = None


class TaggingResponse(BaseModel):
    tagged_count: int
    results: List[TaggingResultItem]


class TagOptionsResponse(BaseModel):
    formats: List[str]
    topics: List[str]
    targets: List[str]


@router.get("/stats", response_model=NicheStatsResponse)
async def get_niche_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get statistics for all niches."""
    try:
        tagger = NicheTagger(db)
        stats = await tagger.get_niche_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tree", response_model=NicheTreeResponse)
async def get_niche_tree(
    db: AsyncSession = Depends(get_db),
):
    """Get hierarchical niche tree structure."""
    try:
        tagger = NicheTagger(db)
        tree = await tagger.get_niche_tree()
        return tree
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=TaggingStatusResponse)
async def get_tagging_status(
    db: AsyncSession = Depends(get_db),
):
    """Get tagging status (how many videos tagged vs untagged)."""
    from sqlalchemy import select, func
    from database.models import Video

    try:
        # Total videos
        total_result = await db.execute(select(func.count(Video.id)))
        total_videos = total_result.scalar() or 0

        # Tagged videos
        tagged_result = await db.execute(
            select(func.count(Video.id)).where(Video.niche_tagged_at != None)
        )
        tagged_videos = tagged_result.scalar() or 0

        untagged_videos = total_videos - tagged_videos
        tag_coverage = (tagged_videos / total_videos * 100) if total_videos > 0 else 0

        return {
            "total_videos": total_videos,
            "tagged_videos": tagged_videos,
            "untagged_videos": untagged_videos,
            "tag_coverage": round(tag_coverage, 1),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tag", response_model=TaggingResponse)
async def tag_videos(
    request: TagVideosRequest,
    db: AsyncSession = Depends(get_db),
):
    """Tag videos with AI-powered niche classification."""
    try:
        tagger = NicheTagger(db)
        results = await tagger.tag_videos(
            video_ids=request.video_ids,
            limit=request.limit,
            only_untagged=request.video_ids is None,
        )

        return {
            "tagged_count": len(results),
            "results": results,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/options", response_model=TagOptionsResponse)
async def get_tag_options():
    """Get available tag options for manual tagging."""
    return {
        "formats": FORMAT_OPTIONS,
        "topics": TOPIC_OPTIONS,
        "targets": TARGET_OPTIONS,
    }


@router.get("/blue-ocean")
async def get_blue_ocean_niches(
    limit: int = Query(10, ge=1, le=50),
    min_videos: int = Query(3, ge=1),
    db: AsyncSession = Depends(get_db),
):
    """Get top blue ocean niches (high success rate + low competition)."""
    try:
        tagger = NicheTagger(db)
        stats = await tagger.get_niche_stats()

        # Filter and sort by blue ocean score
        blue_ocean = [
            n for n in stats["niches"]
            if n["video_count"] >= min_videos
        ][:limit]

        return {
            "count": len(blue_ocean),
            "niches": blue_ocean,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
