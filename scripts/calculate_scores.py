"""
Script to calculate viral scores for all existing videos.
Run this once to update scores for videos collected before the auto-calculation feature.
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from database.connection import async_session_factory
from database.models import Video, Channel
from analyzers.viral_score import ViralScoreCalculator
import structlog

logger = structlog.get_logger()


async def calculate_all_scores():
    """Calculate viral scores for all videos without scores."""
    async with async_session_factory() as session:
        # Get videos without viral_score or exposure_score
        query = select(Video).where(
            (Video.viral_score == None) | (Video.exposure_score == None)
        )
        result = await session.execute(query)
        videos = result.scalars().all()

        if not videos:
            print("No videos need score calculation.")
            return

        print(f"Found {len(videos)} videos to process...")

        calculator = ViralScoreCalculator(session)
        success_count = 0
        error_count = 0

        for i, video in enumerate(videos, 1):
            try:
                # Get subscriber count from channel
                subscriber_count = None
                if video.channel_id:
                    channel_query = select(Channel).where(Channel.id == video.channel_id)
                    channel_result = await session.execute(channel_query)
                    channel = channel_result.scalar_one_or_none()
                    if channel:
                        subscriber_count = channel.subscriber_count

                # Calculate scores
                viral_score, viral_grade, exposure_score, exposure_grade = await calculator.analyze_video(
                    video.video_id,
                    subscriber_count=subscriber_count,
                )

                success_count += 1
                print(f"[{i}/{len(videos)}] {video.title[:40]}... -> viral: {viral_score:.1f} ({viral_grade}), exposure: {exposure_score:.1f} ({exposure_grade})")

            except Exception as e:
                error_count += 1
                print(f"[{i}/{len(videos)}] Error: {video.video_id} - {str(e)}")

        await session.commit()

        print(f"\nCompleted!")
        print(f"  Success: {success_count}")
        print(f"  Errors: {error_count}")


if __name__ == "__main__":
    asyncio.run(calculate_all_scores())
