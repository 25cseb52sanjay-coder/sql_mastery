"""Validate SQL MASTERY content JSON files and syllabus structure."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def validate_content(root: Path) -> list[str]:
    errors: list[str] = []
    if not root.exists():
        return [f"Content directory not found: {root}"]

    for json_path in sorted(root.rglob("*.json")):
        try:
            json.loads(json_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Invalid JSON in {json_path}: {exc}")

    syllabus = root / "syllabus" / "levels.json"
    if not syllabus.exists():
        errors.append(f"Missing required syllabus file: {syllabus}")
    else:
        data = json.loads(syllabus.read_text(encoding="utf-8"))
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
