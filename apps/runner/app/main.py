"""Internal SQL MASTERY sandbox runner API (Phase 5).

This service is strictly private and authenticated via X-Runner-Token.
Actual query execution requires a Docker + MySQL 8.4 runtime; when unavailable,
/execute validates policy and returns 503 rather than faking results.
"""

from __future__ import annotations

import hmac
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

from app.config import get_runner_settings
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
from app.splitter import split_sql_statements

settings = get_runner_settings()
registry = SandboxRegistry(
    max_active=settings.max_active_sandboxes,
    max_per_user=settings.max_sandboxes_per_user,
    idle_timeout_seconds=settings.sandbox_idle_timeout_seconds,
)

app = FastAPI(title="SQL MASTERY Sandbox Runner", version="0.1.0")


def require_runner_token(x_runner_token: str | None = Header(default=None)) -> None:
    if not x_runner_token or not hmac.compare_digest(
        x_runner_token, settings.runner_internal_token
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid runner token.",
        )


class CreateSandboxRequest(BaseModel):
    owner_user_id: str = Field(min_length=1, max_length=128)


class ExecuteRequest(BaseModel):
    owner_user_id: str = Field(min_length=1, max_length=128)
    sql: str = Field(min_length=1)


@app.get("/health")
def health() -> dict[str, Any]:
    reaped = registry.reap_idle()
    return {
        "status": "ok",
        "service": "sql-mastery-runner",
        "active_sandboxes": registry.active_count,
        "reaped_idle": len(reaped),
        "docker_runtime_attached": False,
    }


@app.post(
    "/internal/sandboxes",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_runner_token)],
)
def create_sandbox(payload: CreateSandboxRequest) -> dict[str, Any]:
    try:
        session = registry.create(payload.owner_user_id)
    except SandboxCapacityError as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
        ) from exc
    return {
        "sandbox_id": session.sandbox_id,
        "owner_user_id": session.owner_user_id,
        "status": session.status,
    }


@app.delete(
    "/internal/sandboxes/{sandbox_id}",
    dependencies=[Depends(require_runner_token)],
)
def delete_sandbox(sandbox_id: str, owner_user_id: str) -> dict[str, str]:
    try:
        registry.delete_owned(sandbox_id, owner_user_id)
    except SandboxNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except SandboxForbiddenError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return {"status": "deleted", "sandbox_id": sandbox_id}


@app.post(
    "/internal/sandboxes/{sandbox_id}/tabs/{tab_id}/execute",
    dependencies=[Depends(require_runner_token)],
)
def execute_sql(
    sandbox_id: str,
    tab_id: int,
    payload: ExecuteRequest,
) -> dict[str, Any]:
    try:
        registry.get_owned(sandbox_id, payload.owner_user_id)
        validate_tab_id(tab_id)
        validate_script_size(payload.sql, settings.max_script_bytes)
        statements = split_sql_statements(payload.sql)
        validate_statement_count(statements, settings.max_statements_per_request)
        for stmt in statements:
            validate_statement_policy(stmt)
    except SandboxNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except SandboxForbiddenError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except PolicyViolationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": exc.code, "message": exc.message},
        ) from exc

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=(
            f"SQL validated ({len(statements)} statement(s) on tab {tab_id}), "
            "but no Docker MySQL 8.4 runtime is attached to this runner."
        ),
    )
