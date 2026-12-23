"""Validate SQL MASTERY syllabus, deep theory lessons, and practice questions."""

from __future__ import annotations

import json
import sys
from collections import Counter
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
    "verified_on_mysql_8_4",
    "sections",
)

REQUIRED_SECTION_KEYS = (
    "simple_explanation",
    "overview",
    "learning_objectives",
    "prerequisites",
    "detailed_theory",
    "core_concepts",
    "syntax",
    "syntax_breakdown",
    "worked_examples",
    "step_by_step_walkthrough",
    "common_mistakes",
    "best_practices",
    "real_world_use_cases",
    "practice_exercises",
    "interview_points",
    "key_takeaways",
    "summary",
    "quick_quiz",
    "further_reading",
    "sources",
    "prev_lesson_slug",
    "next_lesson_slug",
)

REQUIRED_QUESTION_KEYS = (
    "id",
    "level",
    "chapter_id",
    "topic_slug",
    "type",
    "difficulty",
    "status",
    "verified_on_mysql_8_4",
    "prompt",
    "dataset_id",
    "tables_used",
    "sample_data",
    "expected_result",
    "hints",
    "solution",
    "explanation",
)

VALID_DIFFICULTIES = {"easy", "medium", "hard"}
VALID_STATUSES = {"draft", "published"}
LEVEL_1_MIN_PROBLEMS = {1: 6, 2: 10, 3: 6, 4: 6, 5: 10, 6: 10, 7: 10}


def validate_lesson(data: dict[str, Any], path: Path) -> list[str]:
    errors: list[str] = []
    for key in REQUIRED_LESSON_KEYS:
        if key not in data:
            errors.append(f"{path}: missing required field '{key}'")

    status = data.get("status")
    if status not in VALID_STATUSES:
        errors.append(f"{path}: invalid status {status!r}")

    verified = data.get("verified_on_mysql_8_4")
    if status == "published" and verified is not True:
        errors.append(f"{path}: published lessons must have verified_on_mysql_8_4=true")

    sections = data.get("sections")
    if not isinstance(sections, dict):
        errors.append(f"{path}: 'sections' must be an object")
        return errors

    for key in REQUIRED_SECTION_KEYS:
        if key not in sections:
            errors.append(f"{path}: missing required section '{key}'")

    examples = sections.get("worked_examples", [])
    if not isinstance(examples, list) or len(examples) < 5:
        errors.append(f"{path}: 'worked_examples' must contain at least 5 examples")
    else:
        for idx, ex in enumerate(examples):
            if not isinstance(ex, dict) or not ex.get("title") or not ex.get("sql"):
                errors.append(f"{path}: worked_examples[{idx}] missing title or sql")
            elif status == "published" and not str(ex.get("output", "")).strip():
                errors.append(f"{path}: published worked_examples[{idx}] must have verified output")

    mistakes = sections.get("common_mistakes", [])
    if not isinstance(mistakes, list) or len(mistakes) == 0:
        errors.append(f"{path}: 'common_mistakes' must be a non-empty list")
    else:
        for idx, m in enumerate(mistakes):
            if not isinstance(m, dict) or not all(
                k in m and str(m[k]).strip() for k in ("mistake", "correction", "why")
            ):
                errors.append(
                    f"{path}: common_mistakes[{idx}] must include mistake, correction, and why"
                )

    sources = sections.get("sources", [])
    if not isinstance(sources, list) or len(sources) == 0:
        errors.append(f"{path}: 'sources' must be a non-empty list")
    else:
        for idx, src in enumerate(sources):
            if not isinstance(src, dict) or not all(
                k in src and str(src[k]).strip() for k in ("title", "url", "date_checked")
            ):
                errors.append(f"{path}: sources[{idx}] must include title, url, and date_checked")
            elif not str(src["url"]).startswith("https://"):
                errors.append(f"{path}: sources[{idx}] url must start with https://")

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


def validate_question(q: dict[str, Any], path: Path) -> list[str]:
    errors: list[str] = []
    qid = q.get("id", "<missing>")
    for key in REQUIRED_QUESTION_KEYS:
        if key not in q:
            errors.append(f"{path} ({qid}): missing required field '{key}'")

    diff = q.get("difficulty")
    if diff not in VALID_DIFFICULTIES:
        errors.append(f"{path} ({qid}): invalid difficulty {diff!r}")

    status = q.get("status")
    if status not in VALID_STATUSES:
        errors.append(f"{path} ({qid}): invalid status {status!r}")

    if status == "published":
        if q.get("verified_on_mysql_8_4") is not True:
            errors.append(f"{path} ({qid}): published question must have verified_on_mysql_8_4=true")
        if not str(q.get("expected_result", "")).strip():
            errors.append(f"{path} ({qid}): published question must have non-empty expected_result")

    hints = q.get("hints")
    if not isinstance(hints, list) or len(hints) == 0:
        errors.append(f"{path} ({qid}): 'hints' must be a non-empty list")
    if not str(q.get("solution", "")).strip():
        errors.append(f"{path} ({qid}): 'solution' must be non-empty")
    if not str(q.get("explanation", "")).strip():
        errors.append(f"{path} ({qid}): 'explanation' must be non-empty")

    return errors


def validate_content(root: Path) -> list[str]:
    errors: list[str] = []
    if not root.exists():
        return [f"Content directory not found: {root}"]

    syllabus = root / "syllabus" / "levels.json"
    published_levels: set[int] = set()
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
                if level.get("published") is True:
                    published_levels.add(lid)
            max_chapter = max(
                (lvl.get("chapters", [0, 0])[1] for lvl in levels if isinstance(lvl.get("chapters"), list)),
                default=0,
            )
            if max_chapter != 84:
                errors.append(f"syllabus/levels.json must cover chapters 1..84 (got max chapter {max_chapter})")

    seen_slugs: set[str] = set()
    seen_qids: set[str] = set()
    chapter_counts: Counter[int] = Counter()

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
            if parsed.get("level") in published_levels and parsed.get("status") != "published":
                errors.append(f"{json_path}: level {parsed.get('level')} is published but lesson is not")

        elif "practice" in json_path.parts:
            questions = parsed.get("questions", [])
            if not isinstance(questions, list):
                errors.append(f"{json_path}: 'questions' must be a list")
                continue
            for q in questions:
                if not isinstance(q, dict):
                    errors.append(f"{json_path}: each question must be an object")
                    continue
                errors.extend(validate_question(q, json_path))
                qid = q.get("id")
                if isinstance(qid, str):
                    if qid in seen_qids:
                        errors.append(f"Duplicate question id '{qid}' in {json_path}")
                    seen_qids.add(qid)
                ch = q.get("chapter_id")
                if isinstance(ch, int):
                    chapter_counts[ch] += 1

    # Verify Level 1 minimum problem counts (no filler)
    for ch, minimum in LEVEL_1_MIN_PROBLEMS.items():
        if chapter_counts[ch] < minimum:
            errors.append(
                f"Chapter {ch} has {chapter_counts[ch]} practice problem(s); minimum required is {minimum}"
            )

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
