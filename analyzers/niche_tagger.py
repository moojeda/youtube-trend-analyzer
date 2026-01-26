"""
AI-powered niche tagging for YouTube videos.
Tags videos with [format, topic, target] to build a niche tree.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from anthropic import Anthropic
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Video, Channel
from config.settings import settings
import structlog

logger = structlog.get_logger()


# Predefined tag options for consistency
FORMAT_OPTIONS = [
    "썰/스토리",      # 이야기 형식
    "정보/교육",      # 정보 전달
    "리뷰/추천",      # 제품/서비스 리뷰
    "브이로그",       # 일상 기록
    "밈/유머",        # 재미 위주
    "뉴스/이슈",      # 시사 이슈
    "튜토리얼",       # 방법 설명
    "챌린지",         # 챌린지 콘텐츠
    "인터뷰",         # 인터뷰/대담
    "기타",
]

TOPIC_OPTIONS = [
    "연애/결혼",
    "재테크/투자",
    "건강/운동",
    "IT/테크",
    "요리/음식",
    "뷰티/패션",
    "게임",
    "여행",
    "자기계발",
    "육아/가족",
    "직장/커리어",
    "부동산",
    "반려동물",
    "엔터테인먼트",
    "스포츠",
    "음악",
    "교육/학습",
    "심리/상담",
    "기타",
]

TARGET_OPTIONS = [
    "MZ세대",         # 20-30대
    "시니어",         # 50대 이상
    "직장인",
    "학생",
    "주부",
    "부모",
    "전문직",
    "창업자",
    "일반",           # 특정 타겟 없음
]


class NicheTagger:
    """AI-powered niche tagger using Claude API."""

    TAGGING_PROMPT = """YouTube Shorts 영상을 분석하여 니치(틈새시장)를 분류해주세요.

## 분류 기준

### 형식 (FORMAT)
{format_options}

### 주제 (TOPIC)
{topic_options}

### 타겟 (TARGET)
{target_options}

## 분석할 영상들
{video_list}

## 응답 형식
각 영상에 대해 JSON 배열로 응답해주세요:
```json
[
  {{
    "video_id": "영상ID",
    "format": "형식",
    "topic": "주제",
    "target": "타겟",
    "confidence": 0.8,
    "reason": "분류 근거 (간단히)"
  }}
]
```

중요:
- 제목과 설명을 기반으로 가장 적합한 태그를 선택하세요
- 확신이 낮으면 confidence를 낮게 설정하세요 (0.0~1.0)
- 반드시 위에 제시된 옵션 중에서만 선택하세요
"""

    def __init__(self, session: AsyncSession, api_key: Optional[str] = None):
        self.session = session
        self.client = Anthropic(api_key=api_key or settings.anthropic_api_key)

    async def tag_videos(
        self,
        video_ids: Optional[List[str]] = None,
        limit: int = 50,
        only_untagged: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Tag videos with niche classification.

        Args:
            video_ids: Specific video IDs to tag (optional)
            limit: Maximum videos to tag at once
            only_untagged: Only tag videos without existing tags

        Returns:
            List of tagging results
        """
        # Get videos to tag
        if video_ids:
            query = select(Video).where(Video.video_id.in_(video_ids))
        elif only_untagged:
            query = select(Video).where(Video.niche_tagged_at == None).limit(limit)
        else:
            query = select(Video).limit(limit)

        result = await self.session.execute(query)
        videos = result.scalars().all()

        if not videos:
            logger.info("No videos to tag")
            return []

        logger.info(f"Tagging {len(videos)} videos")

        # Format video list for prompt
        video_list = self._format_videos(videos)

        # Create prompt
        prompt = self.TAGGING_PROMPT.format(
            format_options="\n".join(f"- {opt}" for opt in FORMAT_OPTIONS),
            topic_options="\n".join(f"- {opt}" for opt in TOPIC_OPTIONS),
            target_options="\n".join(f"- {opt}" for opt in TARGET_OPTIONS),
            video_list=video_list,
        )

        # Call Claude API
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}],
            )

            content = response.content[0].text
            tags = self._parse_response(content)

            # Update videos with tags
            await self._apply_tags(videos, tags)

            logger.info(f"Tagged {len(tags)} videos successfully")
            return tags

        except Exception as e:
            logger.error("Tagging failed", error=str(e))
            raise

    async def get_niche_stats(self) -> Dict[str, Any]:
        """
        Get statistics for all niches.

        Returns:
            Niche statistics including counts and success rates
        """
        # Get all tagged videos with channel info
        query = (
            select(
                Video.niche_format,
                Video.niche_topic,
                Video.niche_target,
                func.count(Video.id).label("video_count"),
                func.avg(Video.view_count).label("avg_views"),
                func.avg(Video.viral_score).label("avg_viral_score"),
            )
            .where(Video.niche_tagged_at != None)
            .group_by(Video.niche_format, Video.niche_topic, Video.niche_target)
        )

        result = await self.session.execute(query)
        rows = result.fetchall()

        niches = []
        for row in rows:
            if row.niche_format and row.niche_topic:
                niche_key = f"{row.niche_format}|{row.niche_topic}|{row.niche_target or '일반'}"

                # Calculate small channel success rate for this niche
                success_rate = await self._calculate_small_channel_success_rate(
                    row.niche_format, row.niche_topic, row.niche_target
                )

                niches.append({
                    "format": row.niche_format,
                    "topic": row.niche_topic,
                    "target": row.niche_target or "일반",
                    "niche_key": niche_key,
                    "video_count": row.video_count,
                    "avg_views": int(row.avg_views) if row.avg_views else 0,
                    "avg_viral_score": round(row.avg_viral_score, 1) if row.avg_viral_score else 0,
                    "small_channel_success_rate": success_rate,
                    "blue_ocean_score": self._calculate_blue_ocean_score(
                        row.video_count, success_rate, row.avg_viral_score
                    ),
                })

        # Sort by blue ocean score
        niches.sort(key=lambda x: x["blue_ocean_score"], reverse=True)

        return {
            "total_tagged": sum(n["video_count"] for n in niches),
            "total_niches": len(niches),
            "niches": niches,
        }

    async def get_niche_tree(self) -> Dict[str, Any]:
        """
        Get hierarchical niche tree structure.

        Returns:
            Tree structure: format > topic > target
        """
        stats = await self.get_niche_stats()

        tree = {}
        for niche in stats["niches"]:
            fmt = niche["format"]
            topic = niche["topic"]
            target = niche["target"]

            if fmt not in tree:
                tree[fmt] = {"topics": {}, "video_count": 0}

            tree[fmt]["video_count"] += niche["video_count"]

            if topic not in tree[fmt]["topics"]:
                tree[fmt]["topics"][topic] = {"targets": {}, "video_count": 0}

            tree[fmt]["topics"][topic]["video_count"] += niche["video_count"]

            tree[fmt]["topics"][topic]["targets"][target] = {
                "video_count": niche["video_count"],
                "avg_views": niche["avg_views"],
                "small_channel_success_rate": niche["small_channel_success_rate"],
                "blue_ocean_score": niche["blue_ocean_score"],
            }

        return {
            "total_tagged": stats["total_tagged"],
            "total_niches": stats["total_niches"],
            "tree": tree,
        }

    async def get_untagged_count(self) -> int:
        """Get count of untagged videos."""
        query = select(func.count(Video.id)).where(Video.niche_tagged_at == None)
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def _calculate_small_channel_success_rate(
        self,
        niche_format: str,
        niche_topic: str,
        niche_target: Optional[str],
    ) -> float:
        """
        Calculate success rate of small channels (< 100K subscribers) in this niche.
        Success = viral_score >= 50 or view_count >= 100K
        """
        # Join with channels to get subscriber count
        base_conditions = [
            Video.niche_format == niche_format,
            Video.niche_topic == niche_topic,
            Video.channel_id != None,
        ]
        if niche_target:
            base_conditions.append(Video.niche_target == niche_target)

        # Total small channel videos in this niche
        total_query = (
            select(func.count(Video.id))
            .join(Channel, Video.channel_id == Channel.id)
            .where(
                and_(
                    *base_conditions,
                    Channel.subscriber_count < 100000,
                    Channel.subscriber_count > 0,
                )
            )
        )
        total_result = await self.session.execute(total_query)
        total = total_result.scalar() or 0

        if total == 0:
            return 0.0

        # Successful small channel videos
        success_query = (
            select(func.count(Video.id))
            .join(Channel, Video.channel_id == Channel.id)
            .where(
                and_(
                    *base_conditions,
                    Channel.subscriber_count < 100000,
                    Channel.subscriber_count > 0,
                    (Video.viral_score >= 50) | (Video.view_count >= 100000),
                )
            )
        )
        success_result = await self.session.execute(success_query)
        success = success_result.scalar() or 0

        return round((success / total) * 100, 1)

    def _calculate_blue_ocean_score(
        self,
        video_count: int,
        success_rate: float,
        avg_viral_score: Optional[float],
    ) -> float:
        """
        Calculate blue ocean score.
        Higher score = better opportunity (high success rate + lower competition)
        """
        # Normalize factors
        # Less videos = less competition = higher score (max at 10 videos)
        competition_factor = max(0, 100 - (video_count * 2)) / 100

        # Higher success rate = better
        success_factor = success_rate / 100

        # Higher avg viral score = proven market
        viral_factor = min((avg_viral_score or 0) / 100, 1.0)

        # Weighted combination
        score = (
            success_factor * 50 +      # Success rate is most important
            competition_factor * 30 +   # Low competition
            viral_factor * 20           # Market validation
        )

        return round(score, 1)

    def _format_videos(self, videos: List[Video]) -> str:
        """Format videos for prompt."""
        lines = []
        for video in videos:
            desc = (video.description or "")[:200]
            lines.append(
                f"- ID: {video.video_id}\n"
                f"  제목: {video.title}\n"
                f"  설명: {desc}...\n"
            )
        return "\n".join(lines)

    def _parse_response(self, content: str) -> List[Dict[str, Any]]:
        """Parse Claude response."""
        try:
            json_match = content
            if "```json" in content:
                json_match = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                json_match = content.split("```")[1].split("```")[0]

            return json.loads(json_match.strip())
        except json.JSONDecodeError:
            logger.warning("Failed to parse tagging response")
            return []

    async def _apply_tags(
        self,
        videos: List[Video],
        tags: List[Dict[str, Any]],
    ) -> None:
        """Apply tags to videos in database."""
        tag_map = {t["video_id"]: t for t in tags}

        for video in videos:
            if video.video_id in tag_map:
                tag = tag_map[video.video_id]
                video.niche_format = tag.get("format")
                video.niche_topic = tag.get("topic")
                video.niche_target = tag.get("target")
                video.niche_tagged_at = datetime.utcnow()

        await self.session.commit()
