"""Practice question endpoints.

Only published questions in published levels are returned.
Solutions and explanations are NEVER returned by list, detail, or hints
endpoints — POST /api/v1/questions/{question_id}/reveal is the sole endpoint
that exposes them.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query, status

router = APIRouter()

_CONTENT_ROOT = Path(__file__).resolve().parents[4] / "content"
_PRACTICE_ROOT = _CONTENT_ROOT / "practice"
_SYLLABUS_PATH = _CONTENT_ROOT / "syllabus" / "levels.json"


def _published_level_ids() -> set[int]:
    if not _SYLLABUS_PATH.exists():
        return set()
    data = json.loads(_SYLLABUS_PATH.read_text(encoding="utf-8"))
    return {lvl["id"] for lvl in data.get("levels", []) if lvl.get("published") is True}


def _load_questions() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not _PRACTICE_ROOT.exists():
        return items
    published_levels = _published_level_ids()
    for path in sorted(_PRACTICE_ROOT.rglob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for q in payload.get("questions", []):
            if q.get("status") == "published" and q.get("level") in published_levels:
                items.append(q)
    return items


@router.get("/questions")
def list_questions(
    chapter_id: int | None = None,
    topic: str | None = Query(default=None, max_length=120),
    difficulty: str | None = Query(default=None, max_length=16),
) -> list[dict[str, Any]]:
    questions = _load_questions()
    if chapter_id is not None:
        questions = [q for q in questions if q.get("chapter_id") == chapter_id]
    if topic:
        t = topic.strip().lower()
        questions = [q for q in questions if str(q.get("topic_slug", "")).lower() == t]
    if difficulty:
        d = difficulty.strip().lower()
        questions = [q for q in questions if str(q.get("difficulty", "")).lower() == d]

    return [
        {
            "id": q["id"],
            "level": q["level"],
            "chapter_id": q["chapter_id"],
            "topic_slug": q["topic_slug"],
            "type": q["type"],
            "difficulty": q["difficulty"],
            "prompt": q["prompt"],
            "dataset_id": q.get("dataset_id"),
            "tables_used": q.get("tables_used", []),
            "sample_data": q.get("sample_data"),
            "expected_result": q.get("expected_result", ""),
            "hint_count": len(q.get("hints", [])),
        }
        for q in questions
    ]


@router.get("/questions/{question_id}")
def get_question(question_id: str) -> dict[str, Any]:
    for q in _load_questions():
        if q.get("id") == question_id:
            return {
                "id": q["id"],
                "level": q["level"],
                "chapter_id": q["chapter_id"],
                "topic_slug": q["topic_slug"],
                "type": q["type"],
                "difficulty": q["difficulty"],
                "prompt": q["prompt"],
                "dataset_id": q.get("dataset_id"),
                "tables_used": q.get("tables_used", []),
                "sample_data": q.get("sample_data"),
                "expected_result": q.get("expected_result", ""),
                "hint_count": len(q.get("hints", [])),
            }
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Question '{question_id}' not found.",
    )


@router.get("/questions/{question_id}/hints")
def get_question_hints(question_id: str) -> dict[str, Any]:
    for q in _load_questions():
        if q.get("id") == question_id:
            return {"id": q["id"], "hints": q.get("hints", [])}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Question '{question_id}' not found.",
    )


@router.post("/questions/{question_id}/reveal")
def reveal_question_solution(question_id: str) -> dict[str, Any]:
    """Sole endpoint allowed to return a question's solution and explanation."""
    for q in _load_questions():
        if q.get("id") == question_id:
            return {
                "id": q["id"],
                "solution": q["solution"],
                "explanation": q["explanation"],
            }
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Question '{question_id}' not found.",
    )
