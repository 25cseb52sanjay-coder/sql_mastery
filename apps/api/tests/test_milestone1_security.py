import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import Settings
from app.core.database import get_db
from app.core.rate_limit import LoginRateLimiter
from app.main import app
from app.routers.auth import _client_ip, login_rate_limiter


class _EmptyDB:
    def scalar(self, _stmt: object) -> None:
        return None


def _fake_request(peer_ip: str, x_forwarded_for: str | None = None) -> SimpleNamespace:
    headers = {"x-forwarded-for": x_forwarded_for} if x_forwarded_for is not None else {}
    return SimpleNamespace(headers=headers, client=SimpleNamespace(host=peer_ip))


class TestMilestone1Security(unittest.TestCase):
    def setUp(self) -> None:
        login_rate_limiter.reset()

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        login_rate_limiter.reset()

    def test_allow_registration_defaults_false(self) -> None:
        self.assertFalse(Settings().allow_registration)

    def test_register_endpoint_disabled_by_default(self) -> None:
        app.dependency_overrides[get_db] = lambda: _EmptyDB()
        with patch("app.routers.auth.get_settings", return_value=Settings(allow_registration=False)):
            client = TestClient(app)
            resp = client.post(
                "/api/v1/auth/register",
                json={"email": "attacker@example.com", "password": "StrongPassword123!"},
            )
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(resp.json()["detail"], "Registration is disabled.")

    def test_production_refuses_default_secrets(self) -> None:
        with self.assertRaises(ValidationError):
            Settings(env="production")

        with self.assertRaises(ValidationError):
            Settings(
                env="production",
                secret_key="a" * 40,
                runner_internal_token="r" * 32,
                database_url="postgresql://u:p@ep-cool.neon.tech/neondb?sslmode=require",
                cookie_secure=False,
            )

        valid = Settings(
            env="production",
            secret_key="a" * 40,
            runner_internal_token="r" * 32,
            database_url="postgresql://u:p@ep-cool.neon.tech/neondb?sslmode=require",
            cookie_secure=True,
            cookie_samesite="lax",
        )
        self.assertEqual(valid.cookie_samesite, "lax")
        self.assertFalse(valid.allow_registration)

    def test_client_ip_ignores_spoofed_headers_and_counts_from_right(self) -> None:
        req = _fake_request("127.0.0.1", "9.9.9.9, 203.0.113.10, 10.0.0.5")

        # Default (trusted_proxy_hops=0): ignore client header, use direct peer IP
        with patch("app.routers.auth.get_settings", return_value=Settings(trusted_proxy_hops=0)):
            self.assertEqual(_client_ip(req), "127.0.0.1")

        # Behind 1 trusted proxy (e.g. Render): take rightmost appended IP
        with patch("app.routers.auth.get_settings", return_value=Settings(trusted_proxy_hops=1)):
            self.assertEqual(_client_ip(req), "10.0.0.5")

        # Behind 2 trusted proxies (e.g. Next.js rewrite + Render): take 2nd from right,
        # ignoring client-prepended 9.9.9.9
        with patch("app.routers.auth.get_settings", return_value=Settings(trusted_proxy_hops=2)):
            self.assertEqual(_client_ip(req), "203.0.113.10")

        # Fewer entries than trusted_proxy_hops falls back to direct peer IP
        short_req = _fake_request("127.0.0.1", "203.0.113.10")
        with patch("app.routers.auth.get_settings", return_value=Settings(trusted_proxy_hops=2)):
            self.assertEqual(_client_ip(short_req), "127.0.0.1")

    def test_one_users_failures_do_not_lock_out_other_users_on_shared_proxy_ip(self) -> None:
        rl = LoginRateLimiter(
            max_attempts=3, max_ip_attempts=50, window_seconds=60, lockout_seconds=120
        )
        shared_proxy_ip = "127.0.0.1"
        for _ in range(3):
            rl.record_failure(ip=shared_proxy_ip, email="alice@example.com", now=100.0)

        # Alice is locked out (even from another IP)
        self.assertIsNotNone(rl.check_allowed(ip=shared_proxy_ip, email="alice@example.com", now=110.0))
        self.assertIsNotNone(rl.check_allowed(ip="198.51.100.1", email="alice@example.com", now=110.0))
        # Bob on the exact same shared proxy IP is NOT locked out
        self.assertIsNone(rl.check_allowed(ip=shared_proxy_ip, email="bob@example.com", now=110.0))
        # Alice unlocks after lockout window passes
        self.assertIsNone(rl.check_allowed(ip=shared_proxy_ip, email="alice@example.com", now=225.0))

    def test_high_ip_burst_cap_still_triggers(self) -> None:
        rl = LoginRateLimiter(
            max_attempts=5, max_ip_attempts=4, window_seconds=60, lockout_seconds=120
        )
        for i in range(4):
            rl.record_failure(ip="203.0.113.5", email=f"u{i}@example.com", now=100.0)
        self.assertIsNotNone(rl.check_allowed(ip="203.0.113.5", email="other@example.com", now=110.0))

    def test_login_endpoint_shared_proxy_isolation_and_429(self) -> None:
        app.dependency_overrides[get_db] = lambda: _EmptyDB()
        client = TestClient(app)
        for _ in range(5):
            r = client.post(
                "/api/v1/auth/login",
                json={"email": "alice@example.com", "password": "wrong-password"},
                headers={"X-Forwarded-For": "1.1.1.1"},
            )
            self.assertEqual(r.status_code, 401)
        locked = client.post(
            "/api/v1/auth/login",
            json={"email": "alice@example.com", "password": "wrong-password"},
            headers={"X-Forwarded-For": "2.2.2.2"},  # spoofed rotation must not bypass
        )
        self.assertEqual(locked.status_code, 429)
        self.assertIn("retry-after", {k.lower() for k in locked.headers.keys()})

        # Different user behind the same proxy IP is NOT locked out
        bob = client.post(
            "/api/v1/auth/login",
            json={"email": "bob@example.com", "password": "wrong-password"},
        )
        self.assertEqual(bob.status_code, 401)


if __name__ == "__main__":
    unittest.main()
