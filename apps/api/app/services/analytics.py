"""Pure analytics calculations for accuracy, streaks, weak topics, and badges (Phase 8)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class AttemptRecord:
    chapter_id: int
    passed: bool


@dataclass(frozen=True)
class BadgeRule:
    slug: str
    title: str
    description: str


BADGE_RULES: tuple[BadgeRule, ...] = (
    BadgeRule(
        slug="first_lesson",
        title="First Step",
        description="Complete your first lesson.",
    ),
    BadgeRule(
        slug="first_query_pass",
        title="Query Solver",
        description="Pass your first practice question.",
    ),
    BadgeRule(
        slug="streak_7",
        title="7-Day Streak",
        description="Complete an activity for 7 consecutive days.",
    ),
    BadgeRule(
        slug="streak_30",
        title="30-Day Streak",
        description="Complete an activity for 30 consecutive days.",
    ),
)


def calculate_accuracy(attempts: list[AttemptRecord]) -> float | None:
    """Return accuracy as a fraction in [0.0, 1.0], or None if no attempts exist."""
    if not attempts:
        return None
    passed = sum(1 for a in attempts if a.passed)
    return round(passed / len(attempts), 4)


def calculate_streak(activity_dates: set[date], today: date) -> int:
    """Calculate current daily streak ending today (or yesterday if not active yet today)."""
    if not activity_dates:
        return 0
    cursor = today if today in activity_dates else today - timedelta(days=1)
    if cursor not in activity_dates:
        return 0
    streak = 0
    while cursor in activity_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def identify_weak_topics(
    attempts: list[AttemptRecord],
    *,
    min_attempts: int = 2,
    threshold: float = 0.6,
) -> list[dict[str, float | int]]:
    """Return chapters below accuracy threshold sorted from weakest to strongest."""
    totals: dict[int, int] = defaultdict(int)
    passes: dict[int, int] = defaultdict(int)
    for attempt in attempts:
        totals[attempt.chapter_id] += 1
        if attempt.passed:
            passes[attempt.chapter_id] += 1

    weak: list[dict[str, float | int]] = []
    for chapter_id, total in totals.items():
        if total < min_attempts:
            continue
        acc = passes[chapter_id] / total
        if acc < threshold:
            weak.append(
                {
                    "chapter_id": chapter_id,
                    "attempts": total,
                    "accuracy": round(acc, 4),
                }
            )
    weak.sort(key=lambda item: (item["accuracy"], -int(item["attempts"])))
    return weak


def evaluate_badges(
    *,
    completed_lessons: int,
    passed_attempts: int,
    streak_days: int,
) -> list[str]:
    """Return slugs of badges earned for the given activity counts."""
    earned: list[str] = []
    if completed_lessons >= 1:
        earned.append("first_lesson")
    if passed_attempts >= 1:
        earned.append("first_query_pass")
    if streak_days >= 7:
        earned.append("streak_7")
    if streak_days >= 30:
        earned.append("streak_30")
    return earned
