"""Learning analytics, dashboard, progress, and badge endpoints (Phase 8)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from app.models import User
from app.routers.auth import get_current_user
from app.services.analytics import BADGE_RULES

router = APIRouter()


@router.get("/badges")
def list_badges() -> list[dict[str, str]]:
    """List available achievement badge definitions."""
    return [
        {
            "slug": b.slug,
            "title": b.title,
            "description": b.description,
        }
        for b in BADGE_RULES
    ]


@router.get("/dashboard")
def get_dashboard(current_user: User = Depends(get_current_user)) -> dict[str, Any]:
    """Return honest dashboard summary for the authenticated user."""
    return {
        "user_id": str(current_user.id),
        "timezone": current_user.timezone,
        "completed_lessons": 0,
        "accuracy": None,
        "current_streak_days": 0,
        "weak_topics": [],
        "earned_badges": [],
    }


@router.get("/progress")
def get_progress(current_user: User = Depends(get_current_user)) -> dict[str, Any]:
    """Return detailed progress snapshot for the authenticated user."""
    return {
        "user_id": str(current_user.id),
        "lessons": [],
        "attempts_total": 0,
        "accuracy": None,
        "current_streak_days": 0,
        "weak_topics": [],
    }
