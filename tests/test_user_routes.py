import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("JWT_SECRET_KEY", "test-key-that-is-at-least-32-bytes-long")

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.dependencies import get_current_user
from backend.routes.user import router as user_router


class UserRouteSecurityTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(user_router)
        self.client = TestClient(app)

    def test_user_me_requires_authentication(self):
        response = self.client.get("/user/me")

        self.assertEqual(response.status_code, 401)

    def test_user_me_response_excludes_password_hash(self):
        user = SimpleNamespace(
            id=1,
            username="Ayush",
            email="ayush@example.com",
            password="stored-password-hash",
        )
        self.client.app.dependency_overrides[get_current_user] = lambda: user

        response = self.client.get("/user/me")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"id": 1, "username": "Ayush", "email": "ayush@example.com"},
        )
        self.assertNotIn("password", response.json())

    def test_public_user_listing_is_removed(self):
        response = self.client.get("/user/")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
