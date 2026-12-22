import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import (
    generate_session_token,
    hash_password,
    hash_session_token,
    session_expiry,
    verify_password,
)


class TestSecurity(unittest.TestCase):
    def test_password_hash_and_verify(self) -> None:
        raw = "CorrectHorseBatteryStaple!"
        hashed = hash_password(raw)
        self.assertTrue(hashed.startswith("scrypt$"))
        self.assertTrue(verify_password(raw, hashed))
        self.assertFalse(verify_password("WrongPassword!", hashed))

    def test_unique_salts_produce_different_hashes(self) -> None:
        raw = "SamePassword123!"
        self.assertNotEqual(hash_password(raw), hash_password(raw))

    def test_malformed_hash_returns_false(self) -> None:
        self.assertFalse(verify_password("abc", "not-a-valid-hash"))
        self.assertFalse(verify_password("", hash_password("abc")))

    def test_empty_password_rejected(self) -> None:
        with self.assertRaises(ValueError):
            hash_password("")

    def test_session_token_hashing_and_expiry(self) -> None:
        t1 = generate_session_token()
        t2 = generate_session_token()
        self.assertNotEqual(t1, t2)
        self.assertEqual(len(hash_session_token(t1)), 64)
        self.assertGreater(session_expiry(1), datetime.now(timezone.utc))


if __name__ == "__main__":
    unittest.main()
