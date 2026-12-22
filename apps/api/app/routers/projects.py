"""Dataset and guided project endpoints (Phase 7)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, status

router = APIRouter()

_CONTENT_ROOT = Path(__file__).resolve().parents[4] / "content"
_DATASETS_PATH = _CONTENT_ROOT / "datasets" / "datasets.json"
_PROJECTS_PATH = _CONTENT_ROOT / "projects" / "projects.json"


@router.get("/datasets")
def list_datasets() -> list[dict[str, Any]]:
    if not _DATASETS_PATH.exists():
        return []
    return json.loads(_DATASETS_PATH.read_text(encoding="utf-8")).get("datasets", [])


@router.get("/projects")
def list_projects() -> list[dict[str, Any]]:
    if not _PROJECTS_PATH.exists():
        return []
    projects = json.loads(_PROJECTS_PATH.read_text(encoding="utf-8")).get("projects", [])
    return [
        {
            "slug": p["slug"],
            "title": p["title"],
            "dataset_id": p["dataset_id"],
            "difficulty": p["difficulty"],
            "summary": p["summary"],
            "step_count": len(p.get("steps", [])),
        }
        for p in projects
    ]


@router.get("/projects/{slug}")
def get_project(slug: str) -> dict[str, Any]:
    if not _PROJECTS_PATH.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    projects = json.loads(_PROJECTS_PATH.read_text(encoding="utf-8")).get("projects", [])
    for p in projects:
        if p.get("slug") == slug:
            return p
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Project '{slug}' not found.",
    )
