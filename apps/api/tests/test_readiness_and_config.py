import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import Response
from fastapi.testclient import TestClient
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import Settings
from app.core.database import get_db
from app.main import app
from app.routers.auth import _set_session_cookie


class _HealthyDB:
    def execute(self, _stmt: object) -> None:
        return None


class _BrokenDB:
    def execute(self, _stmt: object) -> None:
        raise RuntimeError("postgresql://secret_user:super_secret_pw@db.example/prod")


class TestReadinessAndConfig(unittest.TestCase):
    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    def test_health_endpoint(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/v1/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "ok")

    def test_ready_endpoint_connected(self) -> None:
        app.dependency_overrides[get_db] = lambda: _HealthyDB()
        client = TestClient(app)
        resp = client.get("/api/v1/ready")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ready", "database": "connected"})

    def test_ready_endpoint_hides_credentials_on_failure(self) -> None:
        app.dependency_overrides[get_db] = lambda: _BrokenDB()
        client = TestClient(app)
        resp = client.get("/api/v1/ready")
        self.assertEqual(resp.status_code, 503)
        body = resp.text
        self.assertNotIn("super_secret_pw", body)
        self.assertNotIn("secret_user", body)
        self.assertEqual(resp.json()["detail"], "Database is not reachable.")

    def test_database_url_normalization_for_neon(self) -> None:
        s1 = Settings(database_url="postgresql://u:p@ep-cool.neon.tech/neondb?sslmode=require")
        self.assertEqual(
            s1.sqlalchemy_database_url,
            "postgresql+psycopg://u:p@ep-cool.neon.tech/neondb?sslmode=require",
        )
        s2 = Settings(database_url="postgres://u:p@host/db")
        self.assertEqual(s2.sqlalchemy_database_url, "postgresql+psycopg://u:p@host/db")

    def test_cookie_samesite_validation_and_header(self) -> None:
        default_settings = Settings()
        self.assertEqual(default_settings.cookie_samesite, "lax")

        with self.assertRaises(ValidationError):
            Settings(cookie_samesite="invalid")  # type: ignore[arg-type]

        prod_settings = Settings(cookie_secure=True, cookie_samesite="none")
        resp = Response()
        with patch("app.routers.auth.get_settings", return_value=prod_settings):
            _set_session_cookie(resp, "opaque-token")
        cookie_header = resp.headers.get("set-cookie", "").lower()
        self.assertIn("samesite=none", cookie_header)
        self.assertIn("secure", cookie_header)
        self.assertIn("httponly", cookie_header)


if __name__ == "__main__":
    unittest.main()
