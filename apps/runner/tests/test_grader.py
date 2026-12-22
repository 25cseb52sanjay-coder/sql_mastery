import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.grader import GradingRules, ResultSet, grade_result_set


class TestGrader(unittest.TestCase):
    def test_order_insensitive_match_ignores_order(self) -> None:
        exp = ResultSet(columns=("id", "name"), rows=((1, "A"), (2, "B")))
        act = ResultSet(columns=("id", "name"), rows=((2, "B"), (1, "A")))
        verdict = grade_result_set(exp, act, GradingRules(order_sensitive=False))
        self.assertTrue(verdict.passed)

    def test_duplicate_counts_enforced(self) -> None:
        exp = ResultSet(columns=("v",), rows=((1,), (1,), (2,)))
        act = ResultSet(columns=("v",), rows=((1,), (2,), (2,)))
        verdict = grade_result_set(exp, act, GradingRules(order_sensitive=False))
        self.assertFalse(verdict.passed)
        self.assertEqual(verdict.status, "wrong_answer")

    def test_order_sensitive_rejects_swapped_rows(self) -> None:
        exp = ResultSet(columns=("id",), rows=((1,), (2,)))
        act = ResultSet(columns=("id",), rows=((2,), (1,)))
        verdict = grade_result_set(exp, act, GradingRules(order_sensitive=True))
        self.assertFalse(verdict.passed)
        self.assertEqual(verdict.status, "wrong_order_or_value")

    def test_handles_nulls_and_decimal_tolerance(self) -> None:
        exp = ResultSet(columns=("avg_score", "note"), rows=((Decimal("12.345678"), None),))
        act = ResultSet(columns=("avg_score", "note"), rows=((12.3456781, None),))
        verdict = grade_result_set(exp, act, GradingRules(float_tolerance=1e-5))
        self.assertTrue(verdict.passed)

    def test_column_name_check(self) -> None:
        exp = ResultSet(columns=("full_name",), rows=(("Ananya",),))
        act = ResultSet(columns=("name",), rows=(("Ananya",),))
        verdict = grade_result_set(exp, act, GradingRules(check_column_names=True))
        self.assertFalse(verdict.passed)
        self.assertEqual(verdict.status, "column_name_mismatch")

    def test_column_name_case_insensitive(self) -> None:
        exp = ResultSet(columns=("full_name",), rows=(("Ananya",),))
        act = ResultSet(columns=("FULL_NAME",), rows=(("Ananya",),))
        verdict = grade_result_set(
            exp, act, GradingRules(check_column_names=True, case_sensitive_columns=False)
        )
        self.assertTrue(verdict.passed)

    def test_row_and_column_count_mismatch(self) -> None:
        exp = ResultSet(columns=("a", "b"), rows=((1, 2),))
        self.assertEqual(
            grade_result_set(exp, ResultSet(columns=("a",), rows=((1,),))).status,
            "column_count_mismatch",
        )
        self.assertEqual(
            grade_result_set(exp, ResultSet(columns=("a", "b"), rows=())).status,
            "row_count_mismatch",
        )


if __name__ == "__main__":
    unittest.main()
