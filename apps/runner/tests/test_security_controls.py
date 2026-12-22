import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.limits import (
    PolicyViolationError,
    validate_script_size,
    validate_statement_count,
    validate_statement_policy,
    validate_tab_id,
)
from app.sessions import (
    SandboxCapacityError,
    SandboxForbiddenError,
    SandboxNotFoundError,
    SandboxRegistry,
)


class TestSecurityControls(unittest.TestCase):
    def test_blocks_dangerous_statements(self) -> None:
        blocked = [
            "SELECT LOAD_FILE('/etc/passwd')",
            "SELECT 1 INTO OUTFILE '/tmp/x'",
            "SELECT 1 INTO DUMPFILE '/tmp/x'",
            "LOAD DATA LOCAL INFILE '/etc/passwd' INTO TABLE t",
            "GRANT ALL PRIVILEGES ON *.* TO 'a'@'%'",
            "CREATE USER 'hacker'@'%' IDENTIFIED BY 'pw'",
            "SET GLOBAL max_connections = 9999",
        ]
        for stmt in blocked:
            with self.assertRaises(PolicyViolationError, msg=stmt):
                validate_statement_policy(stmt)

    def test_allows_keywords_inside_strings_and_comments(self) -> None:
        validate_statement_policy("SELECT 'GRANT ALL PRIVILEGES' AS note")
        validate_statement_policy("/* LOAD_FILE('/etc/passwd') */ SELECT 1")

    def test_script_size_and_statement_count_limits(self) -> None:
        with self.assertRaises(PolicyViolationError):
            validate_script_size("A" * 100, max_bytes=50)
        with self.assertRaises(PolicyViolationError):
            validate_statement_count([], max_statements=5)
        with self.assertRaises(PolicyViolationError):
            validate_statement_count(["SELECT 1"] * 6, max_statements=5)

    def test_tab_id_bounds(self) -> None:
        validate_tab_id(1)
        validate_tab_id(2)
        with self.assertRaises(PolicyViolationError):
            validate_tab_id(3)

    def test_ownership_and_capacity_enforcement(self) -> None:
        reg = SandboxRegistry(max_active=2, max_per_user=1, idle_timeout_seconds=60)
        s1 = reg.create("user-a")
        with self.assertRaises(SandboxCapacityError):
            reg.create("user-a")
        with self.assertRaises(SandboxForbiddenError):
            reg.get_owned(s1.sandbox_id, "user-b")
        with self.assertRaises(SandboxForbiddenError):
            reg.delete_owned(s1.sandbox_id, "user-b")
        reg.create("user-b")
        with self.assertRaises(SandboxCapacityError):
            reg.create("user-c")
        reg.delete_owned(s1.sandbox_id, "user-a")
        with self.assertRaises(SandboxNotFoundError):
            reg.get_owned(s1.sandbox_id, "user-a")

    def test_idle_reaping(self) -> None:
        reg = SandboxRegistry(max_active=2, max_per_user=1, idle_timeout_seconds=30)
        s1 = reg.create("user-a")
        future = datetime.now(timezone.utc) + timedelta(seconds=60)
        reaped = reg.reap_idle(now=future)
        self.assertEqual(reaped, [s1.sandbox_id])
        self.assertEqual(reg.active_count, 0)


if __name__ == "__main__":
    unittest.main()
