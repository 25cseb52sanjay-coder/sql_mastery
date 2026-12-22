"""Sandbox runner configuration (Phase 5)."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class RunnerSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    runner_internal_token: str = "dev-runner-token"
    sandbox_image: str = "sqlmastery-mysql:8.4"
    sandbox_memory_limit: str = "512m"
    sandbox_cpus: float = 0.5
    sandbox_pids_limit: int = 128
    sandbox_idle_timeout_seconds: int = 1800
    sandbox_query_timeout_seconds: int = 10
    max_active_sandboxes: int = 10
    max_sandboxes_per_user: int = 1
    max_script_bytes: int = 64 * 1024
    max_statements_per_request: int = 50
    max_result_rows: int = 500
    max_result_bytes: int = 1024 * 1024


@lru_cache
def get_runner_settings() -> RunnerSettings:
    return RunnerSettings()
