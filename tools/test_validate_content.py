import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from validate_content import validate_content, validate_lesson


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
            "sections": {"overview": "only one"},
        }
        errors = validate_lesson(bad, Path("bad.json"))
        self.assertTrue(any("missing required section" in err for err in errors))


if __name__ == "__main__":
    unittest.main()
