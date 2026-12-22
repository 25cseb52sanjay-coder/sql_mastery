"""Practice question endpoints (Phase 6).

Reference solutions live strictly outside public question payloads.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, status

router = APIRouter()

_PRACTICE_ROOT = Path(__file__).resolve().parents[4] / "content" / "practice"


def _load_questions() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not _PRACTICE_ROOT.exists():
        return items
    for path in sorted(_PRACTICE_ROOT.rglob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for q in payload.get("questions", []):
            items.append(q)
    return items


@router.get("/questions")
def list_questions(chapter_id: int | None = None) -> list[dict[str, Any]]:
    questions = _load_questions()
    if chapter_id is not None:
        questions = [q for q in questions if q.get("chapter_id") == chapter_id]
    return [
        {
            "id": q["id"],
            "chapter_id": q["chapter_id"],
            "type": q["type"],
            "difficulty": q["difficulty"],
            "prompt": q["prompt"],
            "dataset_id": q.get("dataset_id"),
            "points": q.get("points", 10),
        }
        for q in questions
    ]


@router.get("/questions/{question_id}")
def get_question(question_id: str) -> dict[str, Any]:
    for q in _load_questions():
        if q.get("id") == question_id:
            return {
                "id": q["id"],
                "chapter_id": q["chapter_id"],
                "type": q["type"],
                "difficulty": q["difficulty"],
                "prompt": q["prompt"],
                "dataset_id": q.get("dataset_id"),
                "points": q.get("points", 10),
                "options": q.get("options"),
                "grading_rules": q.get("grading_rules", {}),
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
