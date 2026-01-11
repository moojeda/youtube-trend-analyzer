from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas import IdeasResponse, ContentIdea
from database.connection import get_db
from database.repository import CategoryRepository, TrendReportRepository
from analyzers.ai_analyzer import AIAnalyzer

router = APIRouter()


@router.get("/ideas/{category_id}", response_model=IdeasResponse)
async def get_ideas(
    category_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get AI-generated content ideas for a category."""
    category_repo = CategoryRepository(db)
    report_repo = TrendReportRepository(db)

    category = await category_repo.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Get latest report with ideas
    report = await report_repo.get_latest(category_id)

    if not report or not report.content_ideas:
        raise HTTPException(
            status_code=404,
            detail="No content ideas found. Run analysis first.",
        )

    ideas_data = report.content_ideas.get("ideas", [])

    ideas = []
    for i, idea in enumerate(ideas_data):
        ideas.append(
            ContentIdea(
                id=i + 1,
                title=idea.get("title", ""),
                hook=idea.get("hook", ""),
                outline=idea.get("outline", ""),
                reference_videos=idea.get("reference_videos", []),
                estimated_potential=idea.get("estimated_potential", "B"),
                patterns_used=idea.get("patterns_used", []),
            )
        )

    return IdeasResponse(
        category=category.name,
        category_id=category.id,
        generated_at=report.created_at,
        ideas=ideas,
    )


@router.post("/ideas/{category_id}/generate", response_model=IdeasResponse)
async def generate_ideas(
    category_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Generate new content ideas using AI analysis."""
    category_repo = CategoryRepository(db)

    category = await category_repo.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    try:
        analyzer = AIAnalyzer(db)
        analysis = await analyzer.analyze_trends(category_id)
        await db.commit()

        ideas_data = analysis.get("ideas", [])

        ideas = []
        for i, idea in enumerate(ideas_data):
            ideas.append(
                ContentIdea(
                    id=i + 1,
                    title=idea.get("title", ""),
                    hook=idea.get("hook", ""),
                    outline=idea.get("outline", ""),
                    reference_videos=idea.get("reference_videos", []),
                    estimated_potential=idea.get("estimated_potential", "B"),
                    patterns_used=[],
                )
            )

        return IdeasResponse(
            category=category.name,
            category_id=category.id,
            generated_at=datetime.utcnow(),
            ideas=ideas,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate ideas: {str(e)}",
        )
