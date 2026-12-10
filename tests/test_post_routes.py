import os
import unittest

os.environ.setdefault("JWT_SECRET_KEY", "test-key-that-is-at-least-32-bytes-long")

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.dependencies import get_current_user
from backend.models.categories import Category
from backend.models.posts import Post
from backend.models.users import User
from backend.routes.post import router as post_router
from backend.schemas.post_schema import PostUpdateSchema


class PostRouteTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.session = sessionmaker(bind=self.engine)()
        self.user = User(
            username="test-user",
            email="test@example.com",
            password="hashed-password",
        )
        self.session.add(self.user)
        self.category = Category(name="Technology", slug="technology-123")
        self.session.add(self.category)
        self.session.commit()
        self.session.refresh(self.user)

        app = FastAPI()
        app.include_router(post_router)
        app.dependency_overrides[get_db] = self.override_get_db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app)

    def tearDown(self):
        self.session.close()
        self.engine.dispose()

    def override_get_db(self):
        yield self.session

    def create_post(self):
        return self.client.post(
            "/blog/",
            json={"title": "First post", "content": "Post content"},
        )

    def test_collection_routes_return_empty_lists(self):
        for path in ("/blog/all-blogs", "/blog/", "/blog/drafts"):
            with self.subTest(path=path):
                response = self.client.get(path)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["data"], [])

    def test_create_returns_created_status_and_post_metadata(self):
        response = self.create_post()

        self.assertEqual(response.status_code, 201)
        data = response.json()["data"]
        self.assertEqual(data["status"], "draft")
        self.assertEqual(data["content"], "Post content")
        self.assertIn("id", data)
        self.assertIn("created_at", data)
        self.assertIn("updated_at", data)

    def test_blog_fetch_returns_category_objects(self):
        created = self.client.post(
            "/blog/",
            json={
                "title": "Categorized post",
                "content": "Post content",
                "category_ids": [self.category.id],
            },
        ).json()["data"]
        self.client.patch(f"/blog/{created['slug']}/publish")

        for path in ("/blog/all-blogs", "/blog/"):
            with self.subTest(path=path):
                response = self.client.get(path)

                self.assertEqual(response.status_code, 200)
                post = response.json()["data"][0]
                self.assertEqual(
                    post["categories"],
                    [
                        {
                            "id": self.category.id,
                            "name": "Technology",
                            "slug": "technology-123",
                        }
                    ],
                )

    def test_category_filter_returns_published_posts(self):
        created = self.client.post(
            "/blog/",
            json={
                "title": "Categorized post",
                "content": "Post content",
                "category_ids": [self.category.id],
            },
        ).json()["data"]
        self.client.patch(f"/blog/{created['slug']}/publish")

        response = self.client.get("/blog/category/technology-123")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["data"][0]["categories"][0]["name"],
            "Technology",
        )

    def test_short_category_slug_returns_category_posts(self):
        category = Category(name="Tech", slug="tech")
        self.session.add(category)
        self.session.commit()
        created = self.client.post(
            "/blog/",
            json={
                "title": "Tech post",
                "content": "Post content",
                "category_ids": [category.id],
            },
        ).json()["data"]
        self.client.patch(f"/blog/{created['slug']}/publish")

        response = self.client.get("/blog/tech?page=1&limit=10")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"][0]["slug"], created["slug"])

    def test_patch_updates_only_fields_supplied(self):
        created = self.create_post().json()["data"]

        response = self.client.patch(
            f"/blog/{created['slug']}",
            json={"title": "Updated title"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["title"], "Updated title")
        self.assertEqual(response.json()["data"]["content"], "Post content")

    def test_patch_rejects_empty_update(self):
        with self.assertRaises(ValidationError):
            PostUpdateSchema()

    def test_create_rejects_blank_title(self):
        response = self.client.post(
            "/blog/",
            json={"title": "   ", "content": "Post content"},
        )

        self.assertEqual(response.status_code, 422)

    def test_publish_returns_standard_post_response(self):
        created = self.create_post().json()["data"]

        response = self.client.patch(f"/blog/{created['slug']}/publish")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(set(body), {"status", "message", "data"})
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["message"], "Post published successfully.")
        self.assertEqual(body["data"]["status"], "published")

    def test_get_published_post_increments_view_count(self):
        created = self.create_post().json()["data"]
        self.client.patch(f"/blog/{created['slug']}/publish")

        response = self.client.get(f"/blog/{created['slug']}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["views"], 1)

    def test_get_published_post_does_not_require_authentication(self):
        created = self.create_post().json()["data"]
        self.client.patch(f"/blog/{created['slug']}/publish")

        public_app = FastAPI()
        public_app.include_router(post_router)
        public_app.dependency_overrides[get_db] = self.override_get_db

        response = TestClient(public_app).get(f"/blog/{created['slug']}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["slug"], created["slug"])

    def test_publishing_an_already_published_post_is_idempotent(self):
        created = self.create_post().json()["data"]
        path = f"/blog/{created['slug']}/publish"

        first_response = self.client.patch(path)
        second_response = self.client.patch(path)

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 200)
        self.assertEqual(
            second_response.json()["data"]["status"],
            "published",
        )

    def test_delete_returns_standard_response_without_post_data(self):
        created = self.create_post().json()["data"]

        response = self.client.delete(f"/blog/{created['slug']}")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(set(body), {"status", "message", "data"})
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["message"], "Post deleted successfully.")
        self.assertIsNone(body["data"])

    def test_post_status_rejects_unknown_values(self):
        with self.assertRaises(ValueError):
            Post(
                title="Invalid status",
                slug="invalid-status-1234",
                content="Content",
                author_id=self.user.id,
                status="archived",
            )


if __name__ == "__main__":
    unittest.main()
