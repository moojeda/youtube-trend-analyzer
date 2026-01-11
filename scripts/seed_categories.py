#!/usr/bin/env python3
"""Seed database with initial categories from YAML config."""

import asyncio
import sys
from pathlib import Path

import yaml

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.connection import async_session_factory
from database.repository import CategoryRepository
import structlog

logger = structlog.get_logger()


async def seed_categories():
    """Load categories from YAML and insert into database."""
    config_path = Path(__file__).parent.parent / "config" / "categories.yaml"

    if not config_path.exists():
        logger.error("Categories config not found", path=str(config_path))
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    categories_data = config.get("categories", [])

    async with async_session_factory() as session:
        repo = CategoryRepository(session)

        created = 0
        skipped = 0

        for cat_data in categories_data:
            existing = await repo.get_by_name(cat_data["name"])

            if existing:
                logger.info("Category already exists", name=cat_data["name"])
                skipped += 1
                continue

            await repo.create(
                name=cat_data["name"],
                keywords=cat_data.get("keywords", []),
                target_channels=cat_data.get("target_channels", []),
                is_active=cat_data.get("is_active", True),
            )
            created += 1
            logger.info("Category created", name=cat_data["name"])

        await session.commit()

    logger.info(
        "Category seeding complete",
        created=created,
        skipped=skipped,
        total=len(categories_data),
    )


async def main():
    """Main function."""
    await seed_categories()


if __name__ == "__main__":
    asyncio.run(main())
