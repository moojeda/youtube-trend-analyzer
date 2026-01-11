import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from anthropic import Anthropic
from sqlalchemy.ext.asyncio import AsyncSession

from database.repository import VideoRepository, TrendReportRepository, CategoryRepository
from database.models import Video
from analyzers.pattern_detector import PatternDetector
from config.settings import settings
import structlog

logger = structlog.get_logger()


class AIAnalyzer:
    """AI-powered trend analysis using Claude API."""

    ANALYSIS_PROMPT_TEMPLATE = """
[{category}] 분야 최근 인기 YouTube Shorts 영상 분석

## 영상 데이터
{video_list}

## 패턴 분석 결과
{pattern_data}

## 분석 요청
위 데이터를 기반으로 다음을 분석해주세요:

1. **공통 제목 패턴 및 훅 분석**: 조회수가 높은 영상들의 제목에서 발견되는 공통 패턴
2. **현재 트렌드 주제/소재 파악**: 현재 인기 있는 주제와 콘텐츠 유형
3. **예상되는 다음 트렌드 예측**: 향후 1-2주 내 인기를 끌 것으로 예상되는 주제
4. **벤치마킹 콘텐츠 아이디어 5개 생성**:
   - 각 아이디어에 대해 제목 예시, 핵심 훅, 예상 스크립트 개요 포함

JSON 형식으로 응답해주세요. 다음 구조를 따르세요:
{{
  "title_patterns": {{
    "common_patterns": ["패턴1", "패턴2"],
    "effective_hooks": ["훅1", "훅2"],
    "key_observations": "관찰 내용"
  }},
  "current_trends": {{
    "hot_topics": ["주제1", "주제2"],
    "content_types": ["유형1", "유형2"],
    "observations": "트렌드 관찰"
  }},
  "trend_predictions": {{
    "upcoming_topics": ["예상 주제1", "예상 주제2"],
    "reasoning": "예측 근거"
  }},
  "ideas": [
    {{
      "title": "제안 제목",
      "hook": "첫 3초 훅 문구",
      "outline": "스크립트 개요 (3-4문장)",
      "reference_videos": ["참고 영상 ID"],
      "estimated_potential": "S/A/B 중 하나"
    }}
  ]
}}
"""

    def __init__(self, session: AsyncSession, api_key: Optional[str] = None):
        self.session = session
        self.client = Anthropic(api_key=api_key or settings.anthropic_api_key)
        self.video_repo = VideoRepository(session)
        self.report_repo = TrendReportRepository(session)
        self.category_repo = CategoryRepository(session)
        self.pattern_detector = PatternDetector(session)

    async def analyze_trends(
        self,
        category_id: int,
        max_videos: int = 20,
    ) -> Dict[str, Any]:
        """
        Perform AI trend analysis for a category.

        Args:
            category_id: Category ID to analyze
            max_videos: Maximum videos to include in analysis

        Returns:
            AI analysis results
        """
        category = await self.category_repo.get_by_id(category_id)
        if not category:
            logger.warning("Category not found", category_id=category_id)
            return {}

        # Get top videos
        videos = list(await self.video_repo.get_top_by_category(category_id, limit=max_videos))
        if not videos:
            logger.warning("No videos found for analysis", category_id=category_id)
            return {}

        # Get pattern analysis
        patterns = await self.pattern_detector.analyze_category(category_id)

        # Format video list
        video_list = self._format_video_list(videos)

        # Create prompt
        prompt = self.ANALYSIS_PROMPT_TEMPLATE.format(
            category=category.name,
            video_list=video_list,
            pattern_data=json.dumps(patterns, ensure_ascii=False, indent=2),
        )

        # Call Claude API
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )

            # Parse response
            content = response.content[0].text
            analysis = self._parse_response(content)

            # Save report
            await self._save_report(category_id, videos, patterns, analysis)

            logger.info(
                "AI analysis complete",
                category=category.name,
                ideas_generated=len(analysis.get("ideas", [])),
            )

            return analysis

        except Exception as e:
            logger.error("AI analysis failed", category_id=category_id, error=str(e))
            raise

    async def generate_ideas(
        self,
        category_id: int,
        num_ideas: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Generate content ideas for a category.

        Args:
            category_id: Category ID
            num_ideas: Number of ideas to generate

        Returns:
            List of content idea dictionaries
        """
        analysis = await self.analyze_trends(category_id)
        return analysis.get("ideas", [])[:num_ideas]

    async def get_latest_insights(self, category_id: int) -> Optional[Dict[str, Any]]:
        """
        Get the latest AI insights for a category.

        Args:
            category_id: Category ID

        Returns:
            Latest insights or None
        """
        report = await self.report_repo.get_latest(category_id)
        if not report:
            return None

        return {
            "report_date": report.report_date.isoformat() if report.report_date else None,
            "patterns": report.patterns,
            "ai_insights": report.ai_insights,
            "content_ideas": report.content_ideas,
        }

    def _format_video_list(self, videos: List[Video]) -> str:
        """Format videos for prompt."""
        lines = []
        for i, video in enumerate(videos, 1):
            lines.append(
                f"{i}. [{video.video_id}] {video.title}\n"
                f"   조회수: {video.view_count:,} | 좋아요: {video.like_count:,} | "
                f"바이럴 점수: {video.viral_score} ({video.viral_grade})"
            )
        return "\n".join(lines)

    def _parse_response(self, content: str) -> Dict[str, Any]:
        """Parse Claude response to JSON."""
        try:
            # Try to extract JSON from response
            json_match = content
            if "```json" in content:
                json_match = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                json_match = content.split("```")[1].split("```")[0]

            return json.loads(json_match.strip())
        except json.JSONDecodeError:
            logger.warning("Failed to parse AI response as JSON")
            return {
                "raw_response": content,
                "ideas": [],
            }

    async def _save_report(
        self,
        category_id: int,
        videos: List[Video],
        patterns: Dict[str, Any],
        analysis: Dict[str, Any],
    ) -> None:
        """Save analysis report to database."""
        top_videos = [
            {
                "video_id": v.video_id,
                "title": v.title,
                "viral_score": float(v.viral_score) if v.viral_score else 0,
                "viral_grade": v.viral_grade,
            }
            for v in videos[:10]
        ]

        await self.report_repo.create(
            category_id=category_id,
            report_date=datetime.utcnow().date(),
            top_videos={"videos": top_videos},
            patterns=patterns,
            ai_insights=json.dumps(
                {
                    "title_patterns": analysis.get("title_patterns"),
                    "current_trends": analysis.get("current_trends"),
                    "trend_predictions": analysis.get("trend_predictions"),
                },
                ensure_ascii=False,
            ),
            content_ideas={"ideas": analysis.get("ideas", [])},
        )
