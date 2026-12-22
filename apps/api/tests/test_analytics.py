import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.analytics import (
    AttemptRecord,
    calculate_accuracy,
    calculate_streak,
    evaluate_badges,
    identify_weak_topics,
)


class TestAnalytics(unittest.TestCase):
    def test_accuracy_empty_returns_none(self) -> None:
        self.assertIsNone(calculate_accuracy([]))

    def test_accuracy_computation(self) -> None:
        attempts = [
            AttemptRecord(chapter_id=1, passed=True),
            AttemptRecord(chapter_id=1, passed=True),
            AttemptRecord(chapter_id=2, passed=False),
            AttemptRecord(chapter_id=2, passed=True),
        ]
        self.assertEqual(calculate_accuracy(attempts), 0.75)

    def test_streak_active_today_and_yesterday_grace(self) -> None:
        today = date(2026, 12, 22)
        days = {today - timedelta(days=i) for i in range(4)}
        self.assertEqual(calculate_streak(days, today), 4)

        yesterday_days = {today - timedelta(days=1), today - timedelta(days=2)}
        self.assertEqual(calculate_streak(yesterday_days, today), 2)

        stale_days = {today - timedelta(days=3)}
        self.assertEqual(calculate_streak(stale_days, today), 0)
        self.assertEqual(calculate_streak(set(), today), 0)

    def test_weak_topics_detection(self) -> None:
        attempts = [
            AttemptRecord(chapter_id=1, passed=True),
            AttemptRecord(chapter_id=1, passed=True),
            AttemptRecord(chapter_id=2, passed=False),
            AttemptRecord(chapter_id=2, passed=False),
            AttemptRecord(chapter_id=3, passed=False),  # below min_attempts
            AttemptRecord(chapter_id=4, passed=True),
            AttemptRecord(chapter_id=4, passed=False),
        ]
        weak = identify_weak_topics(attempts, min_attempts=2, threshold=0.6)
        self.assertEqual([w["chapter_id"] for w in weak], [2, 4])
        self.assertEqual(weak[0]["accuracy"], 0.0)
        self.assertEqual(weak[1]["accuracy"], 0.5)

    def test_badge_evaluation(self) -> None:
        self.assertEqual(
            evaluate_badges(completed_lessons=0, passed_attempts=0, streak_days=0),
            [],
        )
        self.assertEqual(
            evaluate_badges(completed_lessons=1, passed_attempts=2, streak_days=7),
            ["first_lesson", "first_query_pass", "streak_7"],
        )
        self.assertEqual(
            evaluate_badges(completed_lessons=5, passed_attempts=10, streak_days=30),
            ["first_lesson", "first_query_pass", "streak_7", "streak_30"],
        )


if __name__ == "__main__":
    unittest.main()
