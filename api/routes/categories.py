from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas import CategoryResponse, CategoryCreate, CategoryUpdate
from database.connection import get_db
from database.repository import CategoryRepository

router = APIRouter()


@router.get("/categories", response_model=List[CategoryResponse])
async def get_categories(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
):
    """Get all categories."""
    repo = CategoryRepository(db)
    if active_only:
        categories = await repo.get_all_active()
    else:
        categories = await repo.get_all()
    return categories


@router.get("/categories/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get category by ID."""
    repo = CategoryRepository(db)
    category = await repo.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.post("/categories", response_model=CategoryResponse)
async def create_category(
    category_data: CategoryCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new category."""
    repo = CategoryRepository(db)

    # Check if category name exists
    existing = await repo.get_by_name(category_data.name)
    if existing:
        raise HTTPException(status_code=400, detail="Category name already exists")

    category = await repo.create(
        name=category_data.name,
        keywords=category_data.keywords,
        target_channels=category_data.target_channels,
        is_active=category_data.is_active,
    )
    await db.commit()
    return category


@router.patch("/categories/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a category."""
    repo = CategoryRepository(db)
    category = await repo.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Update only provided fields
    if category_data.name is not None:
        category.name = category_data.name
    if category_data.keywords is not None:
        category.keywords = category_data.keywords
    if category_data.target_channels is not None:
        category.target_channels = category_data.target_channels
    if category_data.is_active is not None:
        category.is_active = category_data.is_active
    if category_data.region_code is not None:
        category.region_code = category_data.region_code
    if category_data.discovery_filters is not None:
        category.discovery_filters = category_data.discovery_filters.model_dump()

    await db.commit()
    await db.refresh(category)
    return category
