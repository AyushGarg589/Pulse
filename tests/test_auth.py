import os
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch

os.environ.setdefault("JWT_SECRET_KEY", "test-key-that-is-at-least-32-bytes-long")

from jose import jwt

from backend.auth import ALGORITHM, verify_token
from backend.dependencies import get_current_user
from backend.exceptions import UnauthorizedException
from backend.models.users import User


class JwtAuthenticationTests(unittest.TestCase):
    def test_token_signed_with_another_key_is_rejected(self):
        token = jwt.encode(
            {
                "sub": "1",
                "type": "access_token",
                "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
            },
            "your-super-secret-key",
            algorithm=ALGORITHM,
        )

        self.assertIsNone(verify_token(token))

    def test_authenticated_user_is_resolved_from_token_subject(self):
        db = Mock()
        expected_user = object()
        db.query.return_value.filter.return_value.first.return_value = expected_user

        with patch(
            "backend.dependencies.verify_token",
            return_value={"sub": "42", "email": "ayush@gmail.com"},
        ):
            actual_user = get_current_user(token="token", db=db)

        self.assertIs(actual_user, expected_user)
        db.query.assert_called_once_with(User)
        actual_filter = db.query.return_value.filter.call_args.args[0]
        self.assertEqual(actual_filter.left.name, "id")
        self.assertEqual(actual_filter.left.table.name, "users")
        self.assertEqual(actual_filter.right.value, 42)

    def test_invalid_subject_is_rejected(self):
        with patch(
            "backend.dependencies.verify_token",
            return_value={"sub": "not-an-id"},
        ):
            with self.assertRaises(UnauthorizedException):
                get_current_user(token="token", db=Mock())

    def test_backend_refuses_to_start_without_signing_key(self):
        env = os.environ.copy()
        env.pop("JWT_SECRET_KEY", None)
        self.assert_backend_rejects_environment(env)

    def test_backend_refuses_to_start_with_short_signing_key(self):
        env = os.environ.copy()
        env["JWT_SECRET_KEY"] = "too-short"
        self.assert_backend_rejects_environment(env)

    def assert_backend_rejects_environment(self, env):
        project_root = os.path.dirname(os.path.dirname(__file__))
        source_root = os.path.join(project_root, "src")
        env["PYTHONPATH"] = source_root
        env["PYTHON_DOTENV_DISABLED"] = "true"

        result = subprocess.run(
            [sys.executable, "-c", "import backend.auth"],
            cwd=project_root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("JWT_SECRET_KEY", result.stderr)


if __name__ == "__main__":
    unittest.main()
