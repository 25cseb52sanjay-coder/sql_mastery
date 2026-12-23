import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app

_SAMPLE_QUESTION = {
    "id": "q-test-001",
    "level": 1,
    "chapter_id": 1,
    "topic_slug": "introduction-to-databases",
    "type": "sql",
    "difficulty": "easy",
    "status": "published",
    "verified_on_mysql_8_4": True,
    "prompt": "Return 1.",
    "dataset_id": None,
    "tables_used": [],
    "sample_data": None,
    "expected_result": "1",
    "hints": ["Use SELECT."],
    "solution": "SUPER_SECRET_SOLUTION_SQL",
    "explanation": "SUPER_SECRET_EXPLANATION_TEXT",
}


class TestPracticePrivacy(unittest.TestCase):
    def test_unpublished_level1_content_is_hidden(self) -> None:
        client = TestClient(app)
        self.assertEqual(client.get("/api/v1/lessons").json(), [])
        self.assertEqual(client.get("/api/v1/questions").json(), [])

    def test_solutions_only_returned_by_reveal_endpoint(self) -> None:
        client = TestClient(app)
        with patch("app.routers.practice._load_questions", return_value=[_SAMPLE_QUESTION]):
            list_resp = client.get("/api/v1/questions")
            detail_resp = client.get("/api/v1/questions/q-test-001")
            hints_resp = client.get("/api/v1/questions/q-test-001/hints")
            reveal_resp = client.post("/api/v1/questions/q-test-001/reveal")

        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(detail_resp.status_code, 200)
        self.assertEqual(hints_resp.status_code, 200)
        self.assertEqual(reveal_resp.status_code, 200)

        for resp in (list_resp, detail_resp, hints_resp):
            text = resp.text
            self.assertNotIn("SUPER_SECRET_SOLUTION_SQL", text)
            self.assertNotIn("SUPER_SECRET_EXPLANATION_TEXT", text)
            self.assertNotIn('"solution"', text)
            self.assertNotIn('"explanation"', text)

        revealed = reveal_resp.json()
        self.assertEqual(revealed["solution"], "SUPER_SECRET_SOLUTION_SQL")
        self.assertEqual(revealed["explanation"], "SUPER_SECRET_EXPLANATION_TEXT")


if __name__ == "__main__":
    unittest.main()
