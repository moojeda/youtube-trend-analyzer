import pytest

from analyzers.pattern_detector import PatternDetector


class TestPatternDetector:
    """Tests for pattern detection logic."""

    def test_has_emoji(self):
        """Test emoji detection."""
        detector = PatternDetector.__new__(PatternDetector)

        assert detector._has_emoji("Hello! 🎉") is True
        assert detector._has_emoji("Test 👍 message") is True
        assert detector._has_emoji("No emoji here") is False
        assert detector._has_emoji("") is False

    def test_analyze_title_patterns_empty(self):
        """Test analysis with empty titles."""
        detector = PatternDetector.__new__(PatternDetector)

        result = detector.analyze_title_patterns([])
        assert result == {}

    def test_analyze_title_patterns_question(self):
        """Test question pattern detection."""
        detector = PatternDetector.__new__(PatternDetector)

        titles = [
            "이렇게 하면 성공할까?",
            "왜 다들 이것을 모를까?",
            "성공하는 방법",
            "최고의 팁 공개",
        ]

        result = detector.analyze_title_patterns(titles)

        assert result["question_rate"] == 0.5
        assert "avg_title_length" in result

    def test_analyze_title_patterns_numbers(self):
        """Test number usage detection."""
        detector = PatternDetector.__new__(PatternDetector)

        titles = [
            "성공하는 5가지 방법",
            "TOP 10 습관",
            "3분만에 배우기",
            "최고의 팁",
        ]

        result = detector.analyze_title_patterns(titles)

        assert result["number_usage"] == 0.75

    def test_detect_hook_types(self):
        """Test hook type detection."""
        detector = PatternDetector.__new__(PatternDetector)

        titles = [
            "왜 부자들은 이렇게 할까?",
            "지금 당장 시작하세요",
            "아무도 모르는 비밀",
            "전문가가 알려주는 팁",
        ]

        result = detector._detect_hook_types(titles)

        assert "question" in result
        assert "urgency" in result
        assert "exclusive" in result
        assert "authority" in result

    def test_find_optimal_range(self):
        """Test optimal duration range finding."""
        detector = PatternDetector.__new__(PatternDetector)

        durations = [30, 35, 40, 45, 50, 55, 60]
        result = detector._find_optimal_range(durations)

        assert len(result) == 2
        assert result[0] <= result[1]

    def test_find_optimal_range_empty(self):
        """Test optimal range with empty input."""
        detector = PatternDetector.__new__(PatternDetector)

        result = detector._find_optimal_range([])
        assert result == [30, 45]  # Default range
