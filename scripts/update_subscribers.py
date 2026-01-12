"""Update subscriber counts for existing channels."""

import asyncio
import sys
import os
from pathlib import Path

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from database.connection import async_session_factory
from database.models import Channel
from collectors.youtube_api import YouTubeAPI


async def update_all_subscribers():
    """Update subscriber counts for all channels without subscriber data."""
    youtube_api = YouTubeAPI()
    updated = 0
    failed = 0
    skipped = 0

    async with async_session_factory() as session:
        # Get all channels without subscriber count
        result = await session.execute(
            select(Channel).where(
                (Channel.subscriber_count == None) | (Channel.subscriber_count == 0)
            )
        )
        channels = result.scalars().all()

        print(f"Found {len(channels)} channels without subscriber data")

        for channel in channels:
            try:
                channel_info = await youtube_api.get_channel_info(channel.channel_id)
                if channel_info and channel_info.get("subscriber_count"):
                    channel.subscriber_count = channel_info["subscriber_count"]
                    updated += 1
                    print(f"[OK] {channel.channel_id}: {channel_info['subscriber_count']} subscribers")
                else:
                    skipped += 1
                    print(f"[SKIP] {channel.channel_id}: No subscriber data")
            except Exception as e:
                failed += 1
                print(f"[FAIL] {channel.channel_id}: {e}")

            # Small delay to avoid rate limiting
            await asyncio.sleep(0.1)

        await session.commit()

    print(f"\nCompleted: updated={updated}, skipped={skipped}, failed={failed}")
    print(f"\n✅ Updated: {updated} channels")
    print(f"⏭️  Skipped: {skipped} channels")
    print(f"❌ Failed: {failed} channels")


if __name__ == "__main__":
    asyncio.run(update_all_subscribers())
