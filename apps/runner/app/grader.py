"""Deterministic SQL result-set grading engine (Phase 6)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


@dataclass(frozen=True)
class ResultSet:
    columns: tuple[str, ...]
    rows: tuple[tuple[Any, ...], ...]


@dataclass(frozen=True)
class GradingRules:
    order_sensitive: bool = False
    check_column_names: bool = False
    case_sensitive_columns: bool = False
    float_tolerance: float = 1e-6


@dataclass(frozen=True)
class GradingVerdict:
    passed: bool
    status: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)


def _normalize_cell(value: Any, float_tolerance: float) -> Any:
    if value is None:
        return ("null", None)
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, Decimal):
        if float_tolerance > 0:
            quant = round(float(value) / float_tolerance)
            return ("num", quant)
        return ("dec", str(value.normalize()))
    if isinstance(value, (int, float)):
        if float_tolerance > 0:
            quant = round(float(value) / float_tolerance)
            return ("num", quant)
        return ("num", value)
    return (type(value).__name__, value)


def _normalize_columns(columns: tuple[str, ...], case_sensitive: bool) -> tuple[str, ...]:
    if case_sensitive:
        return columns
    return tuple(col.lower() for col in columns)


def grade_result_set(
    expected: ResultSet,
    actual: ResultSet,
    rules: GradingRules | None = None,
) -> GradingVerdict:
    """Compare an actual learner query result against an expected result set."""
    cfg = rules or GradingRules()

    if len(expected.columns) != len(actual.columns):
        return GradingVerdict(
            passed=False,
            status="column_count_mismatch",
            message=f"Expected {len(expected.columns)} column(s), got {len(actual.columns)}.",
            details={
                "expected_columns": len(expected.columns),
                "actual_columns": len(actual.columns),
            },
        )

    if cfg.check_column_names:
        exp_cols = _normalize_columns(expected.columns, cfg.case_sensitive_columns)
        act_cols = _normalize_columns(actual.columns, cfg.case_sensitive_columns)
        if exp_cols != act_cols:
            return GradingVerdict(
                passed=False,
                status="column_name_mismatch",
                message="Returned column names do not match the required names.",
                details={"expected_columns": list(expected.columns), "actual_columns": list(actual.columns)},
            )

    if len(expected.rows) != len(actual.rows):
        return GradingVerdict(
            passed=False,
            status="row_count_mismatch",
            message=f"Expected {len(expected.rows)} row(s), got {len(actual.rows)}.",
            details={"expected_rows": len(expected.rows), "actual_rows": len(actual.rows)},
        )

    exp_norm = [
        tuple(_normalize_cell(cell, cfg.float_tolerance) for cell in row)
        for row in expected.rows
    ]
    act_norm = [
        tuple(_normalize_cell(cell, cfg.float_tolerance) for cell in row)
        for row in actual.rows
    ]

    if cfg.order_sensitive:
        if exp_norm == act_norm:
            return GradingVerdict(passed=True, status="passed", message="Exact match.")
        return GradingVerdict(
            passed=False,
            status="wrong_order_or_value",
            message="Rows do not match expected values or ordering.",
        )

    if Counter(exp_norm) == Counter(act_norm):
        return GradingVerdict(passed=True, status="passed", message="Results match.")

    return GradingVerdict(
        passed=False,
        status="wrong_answer",
        message="Row values or duplicate counts do not match the expected result.",
    )
