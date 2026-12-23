from functools import lru_cache
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_SECRET_KEY = "dev-only-change-in-production-32-bytes-min"
_DEV_RUNNER_TOKEN = "dev-runner-token"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: str = "development"
    app_name: str = "SQL MASTERY"
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:3000"

    database_url: str = "postgresql+psycopg://sqlmastery:changeme@localhost:5432/sqlmastery"

    secret_key: str = _DEV_SECRET_KEY
    session_ttl_hours: int = 168
    cookie_domain: str | None = None
    cookie_secure: bool = False
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"

    # Closed by default everywhere; enable explicitly only when needed.
    allow_registration: bool = False

    # Login brute-force protection
    # trusted_proxy_hops: 0 = ignore X-Forwarded-For (direct peer IP only),
    # 1 = behind Render, 2 = behind Vercel Next.js rewrite + Render.
    trusted_proxy_hops: int = 0
    login_max_attempts: int = 5
    login_ip_max_attempts: int = 50
    login_window_seconds: int = 300
    login_lockout_seconds: int = 300

    runner_url: str = "http://localhost:8090"
    runner_internal_token: str = _DEV_RUNNER_TOKEN

    @model_validator(mode="after")
    def validate_production_defaults(self) -> "Settings":
        if self.env.lower() == "production":
            errors: list[str] = []
            if not self.secret_key or self.secret_key == _DEV_SECRET_KEY or len(self.secret_key) < 32:
                errors.append("SECRET_KEY must be a non-default secret of at least 32 characters.")
            if not self.runner_internal_token or self.runner_internal_token == _DEV_RUNNER_TOKEN:
                errors.append("RUNNER_INTERNAL_TOKEN must be a non-default secret.")
            if not self.database_url or "localhost" in self.database_url or "changeme" in self.database_url:
                errors.append("DATABASE_URL must point to the production PostgreSQL database.")
            if not self.cookie_secure:
                errors.append("COOKIE_SECURE must be true in production.")
            if errors:
                raise ValueError("Invalid production configuration: " + " ".join(errors))
        return self

    @property
    def sqlalchemy_database_url(self) -> str:
        url = self.database_url
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url[len("postgres://") :]
        if url.startswith("postgresql://"):
            return "postgresql+psycopg://" + url[len("postgresql://") :]
        return url

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
