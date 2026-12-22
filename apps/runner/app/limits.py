"""Defense-in-depth SQL execution limits and policy checks.

These checks complement — never replace — container isolation (gVisor, non-root,
dropped capabilities, read-only rootfs, internal network) and MySQL privilege
hardening (no FILE, no SUPER, no SYSTEM_USER, local_infile=0,
secure_file_priv=NULL).
"""

from __future__ import annotations

import re

_BLOCKED_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("file_read", re.compile(r"\bLOAD_FILE\s*\(", re.IGNORECASE)),
    ("file_write_outfile", re.compile(r"\bINTO\s+OUTFILE\b", re.IGNORECASE)),
    ("file_write_dumpfile", re.compile(r"\bINTO\s+DUMPFILE\b", re.IGNORECASE)),
    ("load_data_local", re.compile(r"\bLOAD\s+DATA\s+LOCAL\s+INFILE\b", re.IGNORECASE)),
    ("grant_privileges", re.compile(r"\bGRANT\b", re.IGNORECASE)),
    ("revoke_privileges", re.compile(r"\bREVOKE\b", re.IGNORECASE)),
    ("create_user", re.compile(r"\bCREATE\s+USER\b", re.IGNORECASE)),
    ("alter_user", re.compile(r"\bALTER\s+USER\b", re.IGNORECASE)),
    ("drop_user", re.compile(r"\bDROP\s+USER\b", re.IGNORECASE)),
    ("set_global", re.compile(r"\bSET\s+(GLOBAL|PERSIST|PERSIST_ONLY)\b", re.IGNORECASE)),
)


class PolicyViolationError(ValueError):
    """Raised when a submitted SQL script violates runner safety limits."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _strip_comments_and_strings(sql: str) -> str:
    """Replace string literals and comments with spaces for pattern scanning."""
    out: list[str] = []
    n = len(sql)
    i = 0
    while i < n:
        ch = sql[i]
        if (
            ch == "-"
            and i + 1 < n
            and sql[i + 1] == "-"
            and (i + 2 == n or sql[i + 2] in (" ", "\t", "\r", "\n"))
        ):
            end = sql.find("\n", i + 2)
            i = n if end == -1 else end + 1
            out.append(" ")
            continue
        if ch == "#":
            end = sql.find("\n", i + 1)
            i = n if end == -1 else end + 1
            out.append(" ")
            continue
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            end = sql.find("*/", i + 2)
            i = n if end == -1 else end + 2
            out.append(" ")
            continue
        if ch in ("'", '"'):
            quote = ch
            i += 1
            while i < n:
                c = sql[i]
                if c == "\\" and i + 1 < n:
                    i += 2
                    continue
                if c == quote:
                    if i + 1 < n and sql[i + 1] == quote:
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append("''")
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def validate_script_size(script: str, max_bytes: int) -> None:
    if len(script.encode("utf-8")) > max_bytes:
        raise PolicyViolationError(
            "script_too_large",
            f"SQL script exceeds maximum allowed size of {max_bytes} bytes.",
        )


def validate_statement_count(statements: list[str], max_statements: int) -> None:
    if len(statements) == 0:
        raise PolicyViolationError("empty_script", "No executable SQL statements found.")
    if len(statements) > max_statements:
        raise PolicyViolationError(
            "too_many_statements",
            f"Script has {len(statements)} statements; maximum allowed is {max_statements}.",
        )


def validate_statement_policy(statement: str) -> None:
    sanitized = _strip_comments_and_strings(statement)
    for code, pattern in _BLOCKED_PATTERNS:
        if pattern.search(sanitized):
            raise PolicyViolationError(
                code,
                f"Statement blocked by sandbox security policy ({code}).",
            )


def validate_tab_id(tab_id: int) -> None:
    if tab_id not in (1, 2):
        raise PolicyViolationError(
            "invalid_tab",
            "Only editor tabs 1 and 2 are supported for sandbox connections.",
        )
