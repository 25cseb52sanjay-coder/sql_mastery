"""Content, syllabus, and lesson endpoints (Phases 3–4)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, status

router = APIRouter()

_CONTENT_ROOT = Path(__file__).resolve().parents[4] / "content"
_SYLLABUS_PATH = _CONTENT_ROOT / "syllabus" / "levels.json"


def _load_lessons() -> list[dict[str, Any]]:
    lessons: list[dict[str, Any]] = []
    if not _CONTENT_ROOT.exists():
        return lessons
    for path in sorted(_CONTENT_ROOT.rglob("lesson-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("status") == "published":
            lessons.append(data)
    lessons.sort(key=lambda item: (item.get("level", 0), item.get("chapter", 0), item.get("position", 0)))
    return lessons


@router.get("/syllabus")
def get_syllabus() -> dict[str, Any]:
    """Return syllabus levels from Git-managed content."""
    if not _SYLLABUS_PATH.exists():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Syllabus content file is missing.",
        )
    return json.loads(_SYLLABUS_PATH.read_text(encoding="utf-8"))


@router.get("/lessons")
def list_lessons() -> list[dict[str, Any]]:
    """List published lesson summaries ordered by level, chapter, and position."""
    return [
        {
            "slug": lesson["slug"],
            "level": lesson["level"],
            "chapter": lesson["chapter"],
            "position": lesson["position"],
            "title": lesson["title"],
            "estimated_minutes": lesson["estimated_minutes"],
            "runnable_in_playground": lesson["runnable_in_playground"],
            "overview": lesson["sections"]["overview"],
        }
        for lesson in _load_lessons()
    ]


@router.get("/lessons/{slug}")
def get_lesson(slug: str) -> dict[str, Any]:
    """Return a single published 15-part lesson by slug."""
    for lesson in _load_lessons():
        if lesson.get("slug") == slug:
            return lesson
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Lesson '{slug}' not found.",
    )
