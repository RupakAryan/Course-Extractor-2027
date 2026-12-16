"""Regression tests for safe Elite test-service authorization config."""
import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

CONFIG = str(Path(__file__).resolve().parent / "config.py")

class ConfigTests(unittest.TestCase):
    def _load(self, **overrides):
        env = {"API_ID": "12345", "API_HASH": "test_hash", "BOT_TOKEN": "12345:test_token"}
        env.update(overrides)
        with patch.dict(os.environ, env, clear=True):
            return runpy.run_path(CONFIG)

    def test_elite_owner_fallback(self):
        result = self._load(ELITE_OWNER_ID="123456")
        self.assertEqual(result["auth_users"], [123456])

    def test_explicit_auth_users_override(self):
        result = self._load(ELITE_OWNER_ID="123456", AUTH_USERS="789,123,789")
        self.assertEqual(result["auth_users"], [123, 789])

    def test_reject_invalid_explicit_access_list(self):
        with self.assertRaises(ValueError):
            self._load(ELITE_OWNER_ID="123456", AUTH_USERS="invalid")

    def test_owner_required_without_auth_users(self):
        with self.assertRaises(ValueError):
            self._load()

if __name__ == "__main__":
    unittest.main()
