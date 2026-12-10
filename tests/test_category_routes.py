import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.models.categories import Category
from backend.routes.categories import router as category_router


class CategoryRouteTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.session = sessionmaker(bind=self.engine)()
        self.session.add(
            Category(name="Technology", slug="technology-1234567")
        )
        self.session.commit()

        app = FastAPI()
        app.include_router(category_router)
        app.dependency_overrides[get_db] = self.override_get_db
        self.client = TestClient(app)

    def tearDown(self):
        self.session.close()
        self.engine.dispose()

    def override_get_db(self):
        yield self.session

    def test_patch_updates_category_name(self):
        response = self.client.patch(
            "/categories/technology-1234567",
            json={"name": "  Science  "},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["name"], "Science")
        self.assertEqual(response.json()["data"]["slug"], "science")

    def test_patch_rejects_duplicate_category_name(self):
        self.session.add(Category(name="Science", slug="science"))
        self.session.commit()

        response = self.client.patch(
            "/categories/technology-1234567",
            json={"name": "Science"},
        )

        self.assertEqual(response.status_code, 409)

    def test_patch_rejects_empty_update(self):
        response = self.client.patch("/categories/technology-1234567", json={})

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
