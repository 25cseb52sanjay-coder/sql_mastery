"""Content and syllabus endpoints (Phase 3)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, status

router = APIRouter()

_SYLLABUS_PATH = Path(__file__).resolve().parents[4] / "content" / "syllabus" / "levels.json"


@router.get("/syllabus")
def get_syllabus() -> dict[str, Any]:
    """Return syllabus levels from Git-managed content.

    Unpublished levels remain marked with published=false so the UI hides
    unfinished chapters rather than displaying placeholders.
    """
    if not _SYLLABUS_PATH.exists():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Syllabus content file is missing.",
        )
    data = json.loads(_SYLLABUS_PATH.read_text(encoding="utf-8"))
    return data
