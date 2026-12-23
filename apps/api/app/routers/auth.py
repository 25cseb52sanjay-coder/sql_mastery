"""Authentication routes using HTTP-only server-side sessions."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import LoginRateLimiter
from app.core.security import (
    generate_session_token,
    hash_password,
    hash_session_token,
    session_expiry,
    verify_password,
)
from app.models import AuthSession, User
from app.schemas.auth import LoginRequest, MessageResponse, RegisterRequest, UserResponse

SESSION_COOKIE_NAME = "sqlmastery_session"

router = APIRouter()

_settings = get_settings()
login_rate_limiter = LoginRateLimiter(
    max_attempts=_settings.login_max_attempts,
    max_ip_attempts=_settings.login_ip_max_attempts,
    window_seconds=_settings.login_window_seconds,
    lockout_seconds=_settings.login_lockout_seconds,
)


def _client_ip(request: Request) -> str:
    """Resolve client IP without blindly trusting client-supplied headers.

    When trusted_proxy_hops is 0 (default), X-Forwarded-For is ignored and the
    direct peer address is returned. Behind N trusted reverse proxies (e.g.
    1 for Render, 2 for Next.js rewrite + Render), take the Nth address from
    the right end of X-Forwarded-For, which proxies append and clients cannot
    forge.
    """
    settings = get_settings()
    peer_ip = request.client.host if request.client else "unknown"
    hops = settings.trusted_proxy_hops
    if hops <= 0:
        return peer_ip

    forwarded = request.headers.get("x-forwarded-for")
    if not forwarded:
        return peer_ip

    parts = [part.strip() for part in forwarded.split(",") if part.strip()]
    if len(parts) < hops:
        return peer_ip
    return parts[-hops]


def _set_session_cookie(response: Response, raw_token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.session_ttl_hours * 3600,
        path="/",
        domain=settings.cookie_domain or None,
    )


def _clear_session_cookie(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        domain=settings.cookie_domain or None,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
    )


def _create_session(db: Session, user: User) -> str:
    settings = get_settings()
    raw_token = generate_session_token()
    session_row = AuthSession(
        user_id=user.id,
        token_hash=hash_session_token(raw_token),
        expires_at=session_expiry(settings.session_ttl_hours),
    )
    db.add(session_row)
    db.commit()
    return raw_token


def get_current_user(
    session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
    db: Session = Depends(get_db),
) -> User:
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    token_hash = hash_session_token(session_token)
    now = datetime.now(timezone.utc)
    stmt = (
        select(User)
        .join(AuthSession, AuthSession.user_id == User.id)
        .where(AuthSession.token_hash == token_hash, AuthSession.expires_at > now)
    )
    user = db.scalar(stmt)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session.",
        )
    return user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> User:
    settings = get_settings()
    if not settings.allow_registration:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Registration is disabled.",
        )

    normalized_email = payload.email.lower().strip()
    existing = db.scalar(select(User).where(User.email == normalized_email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role="learner",
        timezone=payload.timezone.strip() or "UTC",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    raw_token = _create_session(db, user)
    _set_session_cookie(response, raw_token)
    return user


@router.post("/login", response_model=UserResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> User:
    normalized_email = payload.email.lower().strip()
    ip = _client_ip(request)

    retry_after = login_rate_limiter.check_allowed(ip=ip, email=normalized_email)
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    user = db.scalar(select(User).where(User.email == normalized_email))
    if user is None or not user.password_hash or not verify_password(
        payload.password, user.password_hash
    ):
        login_rate_limiter.record_failure(ip=ip, email=normalized_email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    login_rate_limiter.record_success(ip=ip, email=normalized_email)
    raw_token = _create_session(db, user)
    _set_session_cookie(response, raw_token)
    return user


@router.post("/logout", response_model=MessageResponse)
def logout(
    response: Response,
    session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
    db: Session = Depends(get_db),
) -> MessageResponse:
    if session_token:
        token_hash = hash_session_token(session_token)
        session_row = db.scalar(
            select(AuthSession).where(AuthSession.token_hash == token_hash)
        )
        if session_row is not None:
            db.delete(session_row)
            db.commit()
    _clear_session_cookie(response)
    return MessageResponse(message="Signed out.")


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
