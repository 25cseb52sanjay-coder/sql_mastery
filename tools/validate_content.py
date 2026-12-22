"""Validate SQL MASTERY syllabus and 15-part lesson JSON files."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REQUIRED_LESSON_KEYS = (
    "slug",
    "level",
    "chapter",
    "position",
    "title",
    "estimated_minutes",
    "runnable_in_playground",
    "status",
    "sections",
)

REQUIRED_SECTION_KEYS = (
    "overview",
    "learning_objectives",
    "prerequisites",
    "core_concepts",
    "syntax",
    "worked_examples",
    "step_by_step_walkthrough",
    "common_mistakes",
    "best_practices",
    "real_world_use_cases",
    "practice_exercises",
    "key_takeaways",
    "quick_quiz",
    "further_reading",
    "next_lesson_slug",
)


def validate_lesson(data: dict[str, Any], path: Path) -> list[str]:
    errors: list[str] = []
    for key in REQUIRED_LESSON_KEYS:
        if key not in data:
            errors.append(f"{path}: missing required field '{key}'")

    sections = data.get("sections")
    if not isinstance(sections, dict):
        errors.append(f"{path}: 'sections' must be an object")
        return errors

    for key in REQUIRED_SECTION_KEYS:
        if key not in sections:
            errors.append(f"{path}: missing required section '{key}'")

    quiz = sections.get("quick_quiz", [])
    if not isinstance(quiz, list):
        errors.append(f"{path}: 'quick_quiz' must be a list")
    else:
        for idx, item in enumerate(quiz):
            options = item.get("options") if isinstance(item, dict) else None
            correct_index = item.get("correct_index") if isinstance(item, dict) else None
            if not isinstance(options, list) or len(options) < 2:
                errors.append(f"{path}: quick_quiz[{idx}] must have at least 2 options")
            elif not isinstance(correct_index, int) or not (0 <= correct_index < len(options)):
                errors.append(f"{path}: quick_quiz[{idx}] has invalid correct_index")

    return errors


def validate_content(root: Path) -> list[str]:
    errors: list[str] = []
    if not root.exists():
        return [f"Content directory not found: {root}"]

    syllabus = root / "syllabus" / "levels.json"
    if not syllabus.exists():
        errors.append(f"Missing required syllabus file: {syllabus}")
    else:
        try:
            data = json.loads(syllabus.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Invalid JSON in {syllabus}: {exc}")
            data = {}
        levels = data.get("levels", [])
        if not isinstance(levels, list) or len(levels) == 0:
            errors.append("syllabus/levels.json must contain a non-empty 'levels' list")
        else:
            seen_ids: set[int] = set()
            for level in levels:
                lid = level.get("id")
                if not isinstance(lid, int) or lid in seen_ids:
                    errors.append(f"Invalid or duplicate level id: {lid!r}")
                seen_ids.add(lid)

    seen_slugs: set[str] = set()
    for json_path in sorted(root.rglob("*.json")):
        if json_path == syllabus:
            continue
        try:
            parsed = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Invalid JSON in {json_path}: {exc}")
            continue

        if "lesson-" in json_path.name:
            errors.extend(validate_lesson(parsed, json_path))
            slug = parsed.get("slug")
            if isinstance(slug, str):
                if slug in seen_slugs:
                    errors.append(f"Duplicate lesson slug '{slug}' in {json_path}")
                seen_slugs.add(slug)

    return errors


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("content")
    errors = validate_content(target)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"Content validation passed for '{target}'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
