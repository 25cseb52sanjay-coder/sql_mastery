"""In-memory login rate limiter with email, (ip, email), and high-threshold IP caps.

Scoping normal lockouts by email and (ip, email) prevents one user's failed
logins from locking out other users sharing the same proxy or NAT IP (such as
the Next.js rewrite proxy or Render). A higher IP-wide threshold still mitigates
credential-stuffing bursts across many accounts.
"""

from __future__ import annotations

import time
from collections import defaultdict, deque


class LoginRateLimiter:
    """Tracks failed login attempts with a sliding window and short lockout."""

    def __init__(
        self,
        *,
        max_attempts: int = 5,
        max_ip_attempts: int = 50,
        window_seconds: int = 300,
        lockout_seconds: int = 300,
    ) -> None:
        self._max_attempts = max_attempts
        self._max_ip_attempts = max_ip_attempts
        self._window = window_seconds
        self._lockout = lockout_seconds
        self._failures: dict[str, deque[float]] = defaultdict(deque)
        self._locked_until: dict[str, float] = {}

    def _prune(self, key: str, now: float) -> None:
        locked = self._locked_until.get(key)
        if locked is not None and locked <= now:
            del self._locked_until[key]
        bucket = self._failures.get(key)
        if bucket is not None:
            cutoff = now - self._window
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if not bucket:
                del self._failures[key]

    def _keys(self, ip: str, email: str) -> tuple[tuple[str, int], ...]:
        return (
            (f"email:{email}", self._max_attempts),
            (f"pair:{ip}:{email}", self._max_attempts),
            (f"ip:{ip}", self._max_ip_attempts),
        )

    def check_allowed(self, *, ip: str, email: str, now: float | None = None) -> int | None:
        """Return seconds remaining in lockout if blocked, otherwise None."""
        ts = time.monotonic() if now is None else now
        retry_after = 0
        for key, _limit in self._keys(ip, email):
            self._prune(key, ts)
            locked = self._locked_until.get(key)
            if locked is not None and locked > ts:
                retry_after = max(retry_after, int(locked - ts) + 1)
        return retry_after if retry_after > 0 else None

    def record_failure(self, *, ip: str, email: str, now: float | None = None) -> None:
        ts = time.monotonic() if now is None else now
        for key, limit in self._keys(ip, email):
            self._prune(key, ts)
            bucket = self._failures[key]
            bucket.append(ts)
            if len(bucket) >= limit:
                self._locked_until[key] = ts + self._lockout
                bucket.clear()

    def record_success(self, *, ip: str, email: str) -> None:
        for key in (f"email:{email}", f"pair:{ip}:{email}"):
            self._failures.pop(key, None)
            self._locked_until.pop(key, None)

    def reset(self) -> None:
        self._failures.clear()
        self._locked_until.clear()
