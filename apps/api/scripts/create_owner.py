"""Create the single owner account in PostgreSQL interactively.

Usage (from apps/api):
    python scripts/create_owner.py

Prompts for email and password (hidden input via getpass). Never stores or
prints the plaintext password.
"""

from __future__ import annotations

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import User


def main() -> int:
    email = input("Owner email: ").strip().lower()
    if not email or "@" not in email:
        print("Error: enter a valid email address.", file=sys.stderr)
        return 1

    timezone = input("Timezone [UTC]: ").strip() or "UTC"

    password = getpass.getpass("Password (min 8 chars): ")
    if len(password) < 8:
        print("Error: password must be at least 8 characters.", file=sys.stderr)
        return 1

    confirm = getpass.getpass("Confirm password: ")
    if password != confirm:
        print("Error: passwords do not match.", file=sys.stderr)
        return 1

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email))
        if existing is not None:
            print("Error: an account with this email already exists.", file=sys.stderr)
            return 1

        user = User(
            email=email,
            password_hash=hash_password(password),
            role="owner",
            timezone=timezone,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"Owner account created for {user.email} (id={user.id}, role={user.role}).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
