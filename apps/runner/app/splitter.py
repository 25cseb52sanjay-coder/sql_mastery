"""DELIMITER-aware MySQL statement splitter.

Handles:
- Custom client DELIMITER directives (e.g., for procedures, functions, triggers)
- Single-quoted strings with backslash and doubled-quote escapes
- Double-quoted strings with backslash and doubled-quote escapes
- Backtick-quoted identifiers with doubled-backtick escapes
- Line comments (-- <whitespace>, #) and block comments (/* ... */)
"""

from __future__ import annotations

import re

_DELIMITER_RE = re.compile(r"^\s*DELIMITER\s+(\S+)\s*$", re.IGNORECASE)


def split_sql_statements(script: str) -> list[str]:
    """Split a MySQL script into executable SQL statements.

    Client-side DELIMITER directives are interpreted and removed from output.
    Empty or comment-only statements are omitted.
    """
    statements: list[str] = []
    buf: list[str] = []
    delimiter = ";"
    n = len(script)
    i = 0
    at_line_start = True

    def flush() -> None:
        raw = "".join(buf).strip()
        buf.clear()
        if raw and _has_sql_content(raw):
            statements.append(raw)

    while i < n:
        ch = script[i]

        # Handle DELIMITER directive at the beginning of a line (outside quotes/comments)
        if at_line_start and ch not in ("\r", "\n"):
            line_end = script.find("\n", i)
            if line_end == -1:
                line_end = n
            line = script[i:line_end].rstrip("\r")
            match = _DELIMITER_RE.match(line)
            if match:
                flush()
                delimiter = match.group(1)
                i = line_end + 1 if line_end < n else n
                at_line_start = True
                continue
            at_line_start = False

        # Single-line comment: -- followed by whitespace or EOF/newline
        if (
            ch == "-"
            and i + 1 < n
            and script[i + 1] == "-"
            and (i + 2 == n or script[i + 2] in (" ", "\t", "\r", "\n"))
        ):
            line_end = script.find("\n", i + 2)
            if line_end == -1:
                buf.append(script[i:])
                i = n
            else:
                buf.append(script[i : line_end + 1])
                i = line_end + 1
                at_line_start = True
            continue

        # Single-line comment: #
        if ch == "#":
            line_end = script.find("\n", i + 1)
            if line_end == -1:
                buf.append(script[i:])
                i = n
            else:
                buf.append(script[i : line_end + 1])
                i = line_end + 1
                at_line_start = True
            continue

        # Block comment: /* ... */ (preserving MySQL conditional comments like /*!50000 ... */)
        if ch == "/" and i + 1 < n and script[i + 1] == "*":
            end = script.find("*/", i + 2)
            if end == -1:
                buf.append(script[i:])
                i = n
            else:
                chunk = script[i : end + 2]
                buf.append(chunk)
                i = end + 2
                at_line_start = False
            continue

        # Quoted strings or identifiers: '...', "...", `...`
        if ch in ("'", '"', "`"):
            quote = ch
            buf.append(ch)
            i += 1
            while i < n:
                c = script[i]
                buf.append(c)
                if quote != "`" and c == "\\" and i + 1 < n:
                    i += 1
                    buf.append(script[i])
                elif c == quote:
                    if i + 1 < n and script[i + 1] == quote:
                        i += 1
                        buf.append(script[i])
                    else:
                        i += 1
                        break
                i += 1
            at_line_start = False
            continue

        # Check active delimiter
        if delimiter and script.startswith(delimiter, i):
            flush()
            i += len(delimiter)
            at_line_start = False
            continue

        buf.append(ch)
        if ch == "\n":
            at_line_start = True
        elif ch not in (" ", "\t", "\r"):
            at_line_start = False
        i += 1

    flush()
    return statements


def _has_sql_content(text: str) -> bool:
    """Return True if text contains anything other than whitespace or comments."""
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch in (" ", "\t", "\r", "\n"):
            i += 1
            continue
        if (
            ch == "-"
            and i + 1 < n
            and text[i + 1] == "-"
            and (i + 2 == n or text[i + 2] in (" ", "\t", "\r", "\n"))
        ):
            line_end = text.find("\n", i + 2)
            i = n if line_end == -1 else line_end + 1
            continue
        if ch == "#":
            line_end = text.find("\n", i + 1)
            i = n if line_end == -1 else line_end + 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            if i + 2 < n and text[i + 2] == "!":
                return True
            end = text.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        return True
    return False
