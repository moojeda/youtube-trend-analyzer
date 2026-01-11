#!/usr/bin/env python3
"""Initialize database with tables and initial data."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text

from database.connection import engine, sync_engine
from database.models import Base
import structlog

logger = structlog.get_logger()


async def init_db():
    """Create all database tables."""
    logger.info("Creating database tables...")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database tables created successfully")


async def check_connection():
    """Check database connection."""
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1"))
            result.fetchone()
        logger.info("Database connection successful")
        return True
    except Exception as e:
        logger.error("Database connection failed", error=str(e))
        return False


async def main():
    """Main function."""
    if not await check_connection():
        logger.error("Cannot connect to database. Please check your configuration.")
        sys.exit(1)

    await init_db()
    logger.info("Database initialization complete")


if __name__ == "__main__":
    asyncio.run(main())
