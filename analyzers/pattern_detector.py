import re
from collections import Counter
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from database.repository import VideoRepository
from database.models import Video
import structlog

logger = structlog.get_logger()


class PatternDetector:
    """Detector for content patterns in viral videos."""

    # Common hook words in Korean
    HOOK_PATTERNS = {
        "question": ["?", "왜", "어떻게", "뭐", "무엇"],
        "urgency": ["지금", "당장", "바로", "즉시"],
        "exclusive": ["비밀", "몰래", "아무도", "절대"],
        "authority": ["전문가", "의사", "교수", "부자"],
        "negative": ["절대", "하지마", "금지", "실수"],
        "list": ["가지", "TOP", "종류", "방법"],
    }

    def __init__(self, session: AsyncSession):
        self.session = session
        self.video_repo = VideoRepository(session)

    def analyze_title_patterns(self, titles: List[str]) -> Dict[str, Any]:
        """
        Analyze patterns in video titles.

        Args:
            titles: List of video titles

        Returns:
            Dictionary of pattern analysis results
        """
        if not titles:
            return {}

        total = len(titles)

        # Count patterns
        question_count = sum(1 for t in titles if "?" in t)
        number_count = sum(1 for t in titles if re.search(r"\d+", t))
        emoji_count = sum(1 for t in titles if self._has_emoji(t))

        # Extract keywords
        all_words = []
        for title in titles:
            words = re.findall(r"[가-힣]+", title)
            all_words.extend(words)

        word_freq = Counter(all_words)
        top_keywords = [word for word, _ in word_freq.most_common(20) if len(word) >= 2]

        # Detect hook types
        hook_types = self._detect_hook_types(titles)

        return {
            "question_rate": round(question_count / total, 3),
            "number_usage": round(number_count / total, 3),
            "emoji_usage": round(emoji_count / total, 3),
            "top_keywords": top_keywords[:10],
            "hook_types": hook_types,
            "avg_title_length": round(sum(len(t) for t in titles) / total, 1),
        }

    def analyze_timing_patterns(self, videos: List[Video]) -> Dict[str, Any]:
        """
        Analyze upload timing patterns.

        Args:
            videos: List of Video objects with viral scores

        Returns:
            Dictionary of timing analysis results
        """
        if not videos:
            return {}

        # Sort by viral score for top performers
        top_videos = sorted(
            [v for v in videos if v.viral_score],
            key=lambda x: float(x.viral_score or 0),
            reverse=True,
        )[:20]

        if not top_videos:
            return {}

        # Analyze day of week
        day_performance = Counter()
        hour_performance = Counter()

        for video in top_videos:
            day = video.published_at.strftime("%a")  # Mon, Tue, etc.
            hour = video.published_at.hour
            day_performance[day] += 1
            hour_performance[hour] += 1

        # Map English day names to Korean
        day_map = {
            "Mon": "월",
            "Tue": "화",
            "Wed": "수",
            "Thu": "목",
            "Fri": "금",
            "Sat": "토",
            "Sun": "일",
        }

        best_days = [
            day_map.get(day, day)
            for day, _ in day_performance.most_common(3)
        ]
        best_hours = [hour for hour, _ in hour_performance.most_common(5)]

        return {
            "best_days": best_days,
            "best_hours": sorted(best_hours),
            "day_distribution": {day_map.get(k, k): v for k, v in day_performance.items()},
            "hour_distribution": dict(hour_performance),
        }

    def analyze_duration_patterns(self, videos: List[Video]) -> Dict[str, Any]:
        """
        Analyze video duration patterns.

        Args:
            videos: List of Video objects

        Returns:
            Dictionary of duration analysis results
        """
        durations = [v.duration for v in videos if v.duration and v.duration > 0]
        if not durations:
            return {}

        # Sort by viral score for top performers
        top_videos = sorted(
            [v for v in videos if v.viral_score and v.duration],
            key=lambda x: float(x.viral_score or 0),
            reverse=True,
        )[:20]

        top_durations = [v.duration for v in top_videos if v.duration]

        return {
            "avg_duration": round(sum(durations) / len(durations), 1),
            "min_duration": min(durations),
            "max_duration": max(durations),
            "optimal_range": self._find_optimal_range(top_durations) if top_durations else [30, 45],
            "avg_top_performers": round(sum(top_durations) / len(top_durations), 1) if top_durations else 0,
        }

    def analyze_engagement_patterns(self, videos: List[Video]) -> Dict[str, Any]:
        """
        Analyze engagement patterns.

        Args:
            videos: List of Video objects

        Returns:
            Dictionary of engagement analysis results
        """
        if not videos:
            return {}

        engagement_rates = []
        like_ratios = []
        comment_ratios = []

        for video in videos:
            if video.view_count > 0:
                engagement_rates.append(
                    (video.like_count + video.comment_count) / video.view_count
                )
                like_ratios.append(video.like_count / video.view_count)
                comment_ratios.append(video.comment_count / video.view_count)

        if not engagement_rates:
            return {}

        return {
            "avg_engagement_rate": round(sum(engagement_rates) / len(engagement_rates), 5),
            "avg_like_ratio": round(sum(like_ratios) / len(like_ratios), 5),
            "avg_comment_ratio": round(sum(comment_ratios) / len(comment_ratios), 5),
            "high_engagement_threshold": round(sorted(engagement_rates, reverse=True)[len(engagement_rates) // 4], 5),
        }

    async def analyze_category(self, category_id: int, days: int = 7) -> Dict[str, Any]:
        """
        Perform full pattern analysis for a category.

        Args:
            category_id: Category ID
            days: Number of days to analyze

        Returns:
            Complete pattern analysis dictionary
        """
        videos = list(await self.video_repo.get_top_by_category(category_id, limit=100, days=days))

        if not videos:
            logger.warning("No videos found for pattern analysis", category_id=category_id)
            return {}

        titles = [v.title for v in videos]

        patterns = {
            "title_patterns": self.analyze_title_patterns(titles),
            "optimal_timing": self.analyze_timing_patterns(videos),
            "duration_analysis": self.analyze_duration_patterns(videos),
            "engagement_analysis": self.analyze_engagement_patterns(videos),
            "sample_size": len(videos),
            "analyzed_at": datetime.utcnow().isoformat(),
        }

        logger.info(
            "Pattern analysis complete",
            category_id=category_id,
            videos_analyzed=len(videos),
        )

        return patterns

    def _has_emoji(self, text: str) -> bool:
        """Check if text contains emoji."""
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map symbols
            "\U0001F1E0-\U0001F1FF"  # flags
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+",
            flags=re.UNICODE,
        )
        return bool(emoji_pattern.search(text))

    def _detect_hook_types(self, titles: List[str]) -> Dict[str, float]:
        """Detect and count hook types in titles."""
        results = {}
        total = len(titles)

        for hook_type, patterns in self.HOOK_PATTERNS.items():
            count = sum(
                1 for title in titles
                if any(p in title for p in patterns)
            )
            results[hook_type] = round(count / total, 3)

        return results

    def _find_optimal_range(self, durations: List[int]) -> List[int]:
        """Find optimal duration range from top performers."""
        if not durations:
            return [30, 45]

        sorted_durations = sorted(durations)
        n = len(sorted_durations)

        # Get 25th and 75th percentile
        lower = sorted_durations[n // 4] if n > 4 else sorted_durations[0]
        upper = sorted_durations[3 * n // 4] if n > 4 else sorted_durations[-1]

        return [lower, upper]
