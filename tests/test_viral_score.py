import pytest

from analyzers.viral_score import ViralScoreCalculator


class TestViralScoreCalculation:
    """Tests for viral score calculation logic."""

    def test_calculate_views_per_hour(self):
        """Test views per hour calculation."""
        # Mock calculator without DB session for pure calculation tests
        calculator = ViralScoreCalculator.__new__(ViralScoreCalculator)

        assert calculator.calculate_views_per_hour(1000, 10) == 100.0
        assert calculator.calculate_views_per_hour(5000, 5) == 1000.0
        assert calculator.calculate_views_per_hour(0, 10) == 0.0
        assert calculator.calculate_views_per_hour(1000, 0) == 0.0

    def test_calculate_subscriber_ratio(self):
        """Test subscriber ratio calculation."""
        calculator = ViralScoreCalculator.__new__(ViralScoreCalculator)

        assert calculator.calculate_subscriber_ratio(10000, 1000) == 10.0
        assert calculator.calculate_subscriber_ratio(500, 1000) == 0.5
        assert calculator.calculate_subscriber_ratio(1000, 0) == 0.0
        assert calculator.calculate_subscriber_ratio(0, 1000) == 0.0

    def test_calculate_engagement_rate(self):
        """Test engagement rate calculation."""
        calculator = ViralScoreCalculator.__new__(ViralScoreCalculator)

        assert calculator.calculate_engagement_rate(100, 50, 1000) == 0.15
        assert calculator.calculate_engagement_rate(0, 0, 1000) == 0.0
        assert calculator.calculate_engagement_rate(100, 50, 0) == 0.0

    def test_calculate_viral_score(self):
        """Test composite viral score calculation."""
        calculator = ViralScoreCalculator.__new__(ViralScoreCalculator)

        # High performance case
        score = calculator.calculate_viral_score(
            views_per_hour=5000,  # 50 normalized
            subscriber_ratio=0.5,  # 50 normalized
            engagement_rate=0.05,  # 50 normalized
        )
        assert score > 0
        assert score <= 100

    def test_get_grade(self):
        """Test grade assignment."""
        calculator = ViralScoreCalculator.__new__(ViralScoreCalculator)

        assert calculator.get_grade(95) == "S"
        assert calculator.get_grade(90) == "S"
        assert calculator.get_grade(85) == "A"
        assert calculator.get_grade(70) == "A"
        assert calculator.get_grade(60) == "B"
        assert calculator.get_grade(50) == "B"
        assert calculator.get_grade(40) == "C"
        assert calculator.get_grade(30) == "C"
        assert calculator.get_grade(20) == "D"
        assert calculator.get_grade(0) == "D"

    def test_grade_boundaries(self):
        """Test exact grade boundaries."""
        calculator = ViralScoreCalculator.__new__(ViralScoreCalculator)

        assert calculator.get_grade(89.9) == "A"
        assert calculator.get_grade(90.0) == "S"
        assert calculator.get_grade(69.9) == "B"
        assert calculator.get_grade(70.0) == "A"
        assert calculator.get_grade(49.9) == "C"
        assert calculator.get_grade(50.0) == "B"
        assert calculator.get_grade(29.9) == "D"
        assert calculator.get_grade(30.0) == "C"
