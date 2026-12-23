import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from validate_content import validate_content, validate_lesson, validate_question


class TestValidateContent(unittest.TestCase):
    def test_repo_content_passes(self) -> None:
        root = Path(__file__).resolve().parents[1] / "content"
        self.assertEqual(validate_content(root), [])

    def test_missing_section_reported(self) -> None:
        bad = {
            "slug": "bad",
            "level": 1,
            "chapter": 1,
            "position": 1,
            "title": "Bad",
            "estimated_minutes": 5,
            "runnable_in_playground": False,
            "status": "draft",
            "verified_on_mysql_8_4": False,
            "sections": {"overview": "only one"},
        }
        errors = validate_lesson(bad, Path("bad.json"))
        self.assertTrue(any("missing required section" in err for err in errors))

    def test_published_lesson_requires_mysql_8_4_verification(self) -> None:
        unverified = {
            "slug": "unverified",
            "level": 1,
            "chapter": 1,
            "position": 1,
            "title": "Unverified",
            "estimated_minutes": 5,
            "runnable_in_playground": False,
            "status": "published",
            "verified_on_mysql_8_4": False,
            "sections": {
                "simple_explanation": "a",
                "overview": "b",
                "learning_objectives": ["c"],
                "prerequisites": ["d"],
                "detailed_theory": [{"heading": "h", "body": "b"}],
                "core_concepts": [{"heading": "h", "body": "b"}],
                "syntax": "SELECT 1;",
                "syntax_breakdown": [{"part": "SELECT 1", "explanation": "x"}],
                "worked_examples": [
                    {"title": f"e{i}", "sql": "SELECT 1;", "output": "", "explanation": "x"}
                    for i in range(5)
                ],
                "step_by_step_walkthrough": ["s"],
                "common_mistakes": [{"mistake": "m", "correction": "c", "why": "w"}],
                "best_practices": ["b"],
                "real_world_use_cases": ["r"],
                "practice_exercises": ["p"],
                "interview_points": [{"question": "q", "answer": "a"}],
                "key_takeaways": ["k"],
                "summary": "s",
                "quick_quiz": [],
                "further_reading": ["f"],
                "sources": [
                    {
                        "title": "MySQL 8.4 Reference Manual",
                        "url": "https://dev.mysql.com/doc/refman/8.4/en/",
                        "date_checked": "2026-12-23",
                    }
                ],
                "prev_lesson_slug": None,
                "next_lesson_slug": None,
            },
        }
        errors = validate_lesson(unverified, Path("u.json"))
        self.assertTrue(any("verified_on_mysql_8_4=true" in err for err in errors))
        self.assertTrue(any("verified output" in err for err in errors))

    def test_published_question_requires_verification_and_expected_result(self) -> None:
        bad_q = {
            "id": "q-1",
            "level": 1,
            "chapter_id": 1,
            "topic_slug": "intro",
            "type": "sql",
            "difficulty": "easy",
            "status": "published",
            "verified_on_mysql_8_4": False,
            "prompt": "p",
            "dataset_id": None,
            "tables_used": [],
            "sample_data": None,
            "expected_result": "",
            "hints": ["h"],
            "solution": "SELECT 1;",
            "explanation": "e",
        }
        errors = validate_question(bad_q, Path("q.json"))
        self.assertTrue(any("verified_on_mysql_8_4=true" in err for err in errors))
        self.assertTrue(any("expected_result" in err for err in errors))


if __name__ == "__main__":
    unittest.main()
