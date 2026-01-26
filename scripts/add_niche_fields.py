"""
Add niche tagging fields to videos table.
Run this script to update the database schema.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from database.connection import async_session_factory
import structlog

logger = structlog.get_logger()


async def add_niche_fields():
    """Add niche_format, niche_topic, niche_target, niche_tagged_at fields to videos table."""
    async with async_session_factory() as session:
        # Check if columns already exist
        check_query = text("PRAGMA table_info(videos)")
        result = await session.execute(check_query)
        columns = [row[1] for row in result.fetchall()]

        fields_to_add = [
            ("niche_format", "VARCHAR(50)"),
            ("niche_topic", "VARCHAR(50)"),
            ("niche_target", "VARCHAR(50)"),
            ("niche_tagged_at", "DATETIME"),
        ]

        for field_name, field_type in fields_to_add:
            if field_name not in columns:
                alter_query = text(f"ALTER TABLE videos ADD COLUMN {field_name} {field_type}")
                await session.execute(alter_query)
                print(f"Added column: {field_name}")
            else:
                print(f"Column already exists: {field_name}")

        await session.commit()
        print("\nNiche fields migration completed!")


if __name__ == "__main__":
    asyncio.run(add_niche_fields())
