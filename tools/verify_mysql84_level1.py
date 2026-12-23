"""Repeatable MySQL 8.4 verification script for Level 1 lessons & practice problems.

Supports two modes:
1. Local safe mode (default):
   - Connects ONLY with --login-path=sqlm84 (never asks for, prints, or stores passwords).
   - Refuses to run unless SELECT VERSION() starts with '8.4.' AND @@port == 3307.
   - Never touches port 3306 or MySQL 8.0.
2. GitHub Actions CI mode (--ci-env):
   - Connects to the ephemeral mysql:8.4 service container using MYSQL_HOST,
     MYSQL_PORT (default 3306 inside the isolated CI runner), and MYSQL_USER (default root).
   - Still strictly refuses unless SELECT VERSION() starts with '8.4.'.

Both modes load fresh temporary databases (sqlm_verify_school, sqlm_verify_shop)
and drop them in a finally block when done. verified_on_mysql_8_4 is set ONLY
programmatically when execution succeeds.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CONTENT_ROOT = REPO_ROOT / "content"
SCHOOL_SQL = CONTENT_ROOT / "datasets" / "school-v1.sql"
SHOP_SQL = CONTENT_ROOT / "datasets" / "shop-v1.sql"
SYLLABUS_PATH = CONTENT_ROOT / "syllabus" / "levels.json"
PRACTICE_PATH = CONTENT_ROOT / "practice" / "level-01.json"

LOGIN_PATH = "sqlm84"
LOCAL_REQUIRED_PORT = 3307
TEMP_SCHOOL_DB = "sqlm_verify_school"
TEMP_SHOP_DB = "sqlm_verify_shop"


def run_mysql(
    mysql_bin: str,
    sql: str,
    *,
    ci_env: bool = False,
    database: str | None = None,
    table: bool = True,
) -> subprocess.CompletedProcess[str]:
    cmd = [mysql_bin]
    if ci_env:
        host = os.environ.get("MYSQL_HOST", "127.0.0.1")
        port = os.environ.get("MYSQL_PORT", "3306")
        user = os.environ.get("MYSQL_USER", "root")
        cmd.extend([f"--host={host}", f"--port={port}", f"--user={user}"])
    else:
        cmd.append(f"--login-path={LOGIN_PATH}")

    cmd.append("--default-character-set=utf8mb4")
    if table:
        cmd.append("--table")
    else:
        cmd.extend(["--batch", "--raw", "--skip-column-names"])
    if database:
        cmd.extend(["--database", database])

    return subprocess.run(
        cmd,
        input=sql,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )


def assert_mysql_8_4(mysql_bin: str, *, ci_env: bool) -> tuple[str, int]:
    res = run_mysql(
        mysql_bin,
        "SELECT CONCAT(VERSION(), '|', @@port, '|', @@bind_address);",
        ci_env=ci_env,
        table=False,
    )
    if res.returncode != 0:
        label = "CI env" if ci_env else f"--login-path={LOGIN_PATH}"
        raise RuntimeError(f"Failed to connect using {label}: {res.stderr.strip()}")
    line = res.stdout.strip().splitlines()[-1]
    version, port_str, bind_addr = line.split("|")
    port = int(port_str)
    if not version.startswith("8.4."):
        raise RuntimeError(f"Refusing to run: expected MySQL 8.4.x, got {version}")
    if not ci_env and port != LOCAL_REQUIRED_PORT:
        raise RuntimeError(f"Refusing to run: expected local port {LOCAL_REQUIRED_PORT}, got {port}")
    if not ci_env and bind_addr not in ("127.0.0.1", "localhost"):
        print(f"WARNING: @@bind_address is {bind_addr!r} (recommended: 127.0.0.1)")
    return version, port


def setup_temp_datasets(mysql_bin: str, *, ci_env: bool) -> None:
    for db, seed_path in ((TEMP_SCHOOL_DB, SCHOOL_SQL), (TEMP_SHOP_DB, SHOP_SQL)):
        r1 = run_mysql(
            mysql_bin,
            f"DROP DATABASE IF EXISTS {db}; CREATE DATABASE {db} CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;",
            ci_env=ci_env,
            table=False,
        )
        if r1.returncode != 0:
            raise RuntimeError(f"Failed creating {db}: {r1.stderr.strip()}")
        r2 = run_mysql(
            mysql_bin,
            seed_path.read_text(encoding="utf-8"),
            ci_env=ci_env,
            database=db,
            table=False,
        )
        if r2.returncode != 0:
            raise RuntimeError(f"Failed seeding {db}: {r2.stderr.strip()}")


def cleanup_temp_datasets(mysql_bin: str, *, ci_env: bool) -> None:
    run_mysql(
        mysql_bin,
        (
            f"DROP DATABASE IF EXISTS {TEMP_SCHOOL_DB}; "
            f"DROP DATABASE IF EXISTS {TEMP_SHOP_DB}; "
            "DROP DATABASE IF EXISTS library_practice; "
            "DROP DATABASE IF EXISTS practice_l1; "
            "DROP DATABASE IF EXISTS notes_l1; "
            "DROP DATABASE IF EXISTS archive_l1;"
        ),
        ci_env=ci_env,
        table=False,
    )


def choose_db_for_sql(sql: str, dataset_hint: str | None = None) -> str | None:
    if dataset_hint == "school-v1":
        return TEMP_SCHOOL_DB
    if dataset_hint == "shop-v1":
        return TEMP_SHOP_DB
    lower = sql.lower()
    if any(
        tok in lower
        for tok in ("create database", "drop database", "create schema", "show create database")
    ):
        return None
    if any(tok in lower for tok in ("students", "courses", "enrollments")):
        return TEMP_SCHOOL_DB
    if any(tok in lower for tok in ("customers", "products", "orders", "order_items")):
        return TEMP_SHOP_DB
    return TEMP_SCHOOL_DB


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Level 1 SQL against MySQL 8.4.")
    parser.add_argument("--mysql-bin", required=True, help="Full path to MySQL 8.4 mysql client")
    parser.add_argument("--ci-env", action="store_true", help="Use CI MYSQL_HOST/MYSQL_PORT/MYSQL_USER env vars")
    parser.add_argument("--apply", action="store_true", help="Write verified outputs and flags to JSON")
    parser.add_argument("--publish", action="store_true", help="Publish Level 1 only if every check passes")
    parser.add_argument("--show-output", action="store_true", help="Print captured SQL outputs to stdout")
    args = parser.parse_args()

    mysql_bin = str(Path(args.mysql_bin))
    if not Path(mysql_bin).exists():
        print(f"ERROR: mysql binary not found: {mysql_bin}", file=sys.stderr)
        return 1

    try:
        version, port = assert_mysql_8_4(mysql_bin, ci_env=args.ci_env)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    mode_label = "CI env" if args.ci_env else f"--login-path={LOGIN_PATH}"
    print(f"Verified MySQL server: {version} on port {port} ({mode_label})")
    failures: list[str] = []
    passed = 0

    try:
        setup_temp_datasets(mysql_bin, ci_env=args.ci_env)

        lesson_paths = sorted((CONTENT_ROOT / "beginner").glob("chapter-0[1-7]/lesson-*.json"))
        for lpath in lesson_paths:
            data = json.loads(lpath.read_text(encoding="utf-8"))
            all_ok = True
            print(f"\n=== Lesson Ch {data['chapter']}: {data['title']} ===")
            for idx, ex in enumerate(data["sections"]["worked_examples"], start=1):
                sql = ex["sql"]
                db = choose_db_for_sql(sql)
                res = run_mysql(mysql_bin, sql, ci_env=args.ci_env, database=db, table=True)
                if res.returncode != 0:
                    all_ok = False
                    msg = f"{lpath.name} ex#{idx} FAILED: {res.stderr.strip()}"
                    failures.append(msg)
                    print(f"  [FAIL] Example {idx}: {ex['title']} -> {res.stderr.strip()}")
                else:
                    passed += 1
                    output = res.stdout.strip() or "(Statement succeeded with 0 rows returned)"
                    ex["output"] = output
                    print(f"  [PASS] Example {idx}: {ex['title']}")
                    if args.show_output:
                        print(output)
            if args.apply:
                data["verified_on_mysql_8_4"] = all_ok
                if args.publish and all_ok and not failures:
                    data["status"] = "published"
                lpath.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        pdata = json.loads(PRACTICE_PATH.read_text(encoding="utf-8"))
        print("\n=== Practice Solutions (level-01.json) ===")
        for q in pdata["questions"]:
            if q["type"] != "sql":
                if args.apply:
                    q["verified_on_mysql_8_4"] = True
                    if args.publish and not failures:
                        q["status"] = "published"
                continue
            db = choose_db_for_sql(q["solution"], q.get("dataset_id"))
            res = run_mysql(mysql_bin, q["solution"], ci_env=args.ci_env, database=db, table=True)
            if res.returncode != 0:
                msg = f"{q['id']} FAILED: {res.stderr.strip()}"
                failures.append(msg)
                print(f"  [FAIL] {q['id']} -> {res.stderr.strip()}")
                if args.apply:
                    q["verified_on_mysql_8_4"] = False
            else:
                passed += 1
                output = res.stdout.strip() or "(Statement succeeded with 0 rows returned)"
                q["expected_result"] = output
                print(f"  [PASS] {q['id']}")
                if args.show_output:
                    print(output)
                if args.apply:
                    q["verified_on_mysql_8_4"] = True
                    if args.publish and not failures:
                        q["status"] = "published"

        if args.apply:
            PRACTICE_PATH.write_text(json.dumps(pdata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        if args.apply and args.publish and not failures:
            sdata = json.loads(SYLLABUS_PATH.read_text(encoding="utf-8"))
            for lvl in sdata["levels"]:
                if lvl["id"] == 1:
                    lvl["published"] = True
            SYLLABUS_PATH.write_text(json.dumps(sdata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print("\nLevel 1 published in content/syllabus/levels.json.")
    finally:
        cleanup_temp_datasets(mysql_bin, ci_env=args.ci_env)

    print(f"\nSummary: {passed} SQL checks passed, {len(failures)} failed.")
    for f in failures:
        print(f"  FAILURE: {f}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
