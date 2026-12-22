"""In-memory sandbox session registry with ownership checks and idle reaping."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from uuid import uuid4


class SandboxError(Exception):
    """Base error for sandbox lifecycle operations."""


class SandboxNotFoundError(SandboxError):
    pass


class SandboxForbiddenError(SandboxError):
    pass


class SandboxCapacityError(SandboxError):
    pass


@dataclass
class SandboxSession:
    sandbox_id: str
    owner_user_id: str
    status: str = "pending_runtime"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_used_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def touch(self) -> None:
        self.last_used_at = datetime.now(timezone.utc)


class SandboxRegistry:
    """Tracks active learner sandboxes and enforces ownership and pool limits."""

    def __init__(
        self,
        *,
        max_active: int = 10,
        max_per_user: int = 1,
        idle_timeout_seconds: int = 1800,
    ) -> None:
        self._max_active = max_active
        self._max_per_user = max_per_user
        self._idle_timeout = timedelta(seconds=idle_timeout_seconds)
        self._sessions: dict[str, SandboxSession] = {}

    def reap_idle(self, now: datetime | None = None) -> list[str]:
        cutoff = (now or datetime.now(timezone.utc)) - self._idle_timeout
        expired = [
            sid for sid, session in self._sessions.items() if session.last_used_at <= cutoff
        ]
        for sid in expired:
            del self._sessions[sid]
        return expired

    def create(self, owner_user_id: str) -> SandboxSession:
        self.reap_idle()
        user_count = sum(
            1 for s in self._sessions.values() if s.owner_user_id == owner_user_id
        )
        if user_count >= self._max_per_user:
            raise SandboxCapacityError(
                f"User already has the maximum of {self._max_per_user} active sandbox(es)."
            )
        if len(self._sessions) >= self._max_active:
            raise SandboxCapacityError(
                "All sandbox slots are currently busy. Please wait and retry."
            )
        sandbox_id = str(uuid4())
        session = SandboxSession(sandbox_id=sandbox_id, owner_user_id=owner_user_id)
        self._sessions[sandbox_id] = session
        return session

    def get_owned(self, sandbox_id: str, owner_user_id: str) -> SandboxSession:
        session = self._sessions.get(sandbox_id)
        if session is None:
            raise SandboxNotFoundError(f"Sandbox '{sandbox_id}' not found.")
        if session.owner_user_id != owner_user_id:
            raise SandboxForbiddenError("You do not own this sandbox.")
        session.touch()
        return session

    def delete_owned(self, sandbox_id: str, owner_user_id: str) -> None:
        self.get_owned(sandbox_id, owner_user_id)
        del self._sessions[sandbox_id]

    @property
    def active_count(self) -> int:
        return len(self._sessions)
