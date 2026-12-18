import os
from typing import Optional

os.environ.setdefault("DB_USER", "postgres")
os.environ.setdefault("DB_PASSWORD", "postgres")
os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_PORT", "5432")
os.environ.setdefault("DB_NAME", "test_db")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from user_backend.__main__ import app
from user_backend.models.base import Base
from user_backend.models.user import User
from user_backend.routers import user as user_router

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


class TestDatabase:
    def __init__(self, url: Optional[str] = None):
        self.session = None

    def __enter__(self):
        self.session = TestSession()
        return self.session

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.session.rollback()
        else:
            self.session.commit()

        self.session.close()
        self.session = None
        return False


user_router.Database = TestDatabase

Base.metadata.create_all(bind=test_engine)

client = TestClient(app)


def create_test_user():
    data = {
        "name": "Test User",
        "age": 20,
        "male": True,
    }

    response = client.post(
        "/api/v1/users/",
        json=data,
    )

    assert response.status_code == 201

    user_id = response.json()

    return user_id, data


def test_get_existing_user():
    user_id, data = create_test_user()

    response = client.get("/api/v1/users/")

    assert response.status_code == 200

    users = response.json()

    assert any(
        user["id"] == user_id
        and user["name"] == data["name"]
        and user["age"] == data["age"]
        and user["male"] == data["male"]
        for user in users
    )


def test_get_unexisting_user():
    response = client.put(
        "/api/v1/users/999999",
        json={"name": "Unknown User"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_create_user_with_valid_data():
    data = {
        "name": "Alex Smith",
        "age": 25,
        "male": True,
    }

    response = client.post(
        "/api/v1/users/",
        json=data,
    )

    assert response.status_code == 201
    assert isinstance(response.json(), int)


def test_create_user_with_invalid_data():
    data = {
        "name": "Alex Smith",
    }

    response = client.post(
        "/api/v1/users/",
        json=data,
    )

    assert response.status_code == 422


def test_update_user():
    user_id, data = create_test_user()

    updated_data = {
        "name": "Ivan Updated",
    }

    response = client.put(
        f"/api/v1/users/{user_id}",
        json=updated_data,
    )

    assert response.status_code == 204

    get_response = client.get("/api/v1/users/")

    assert get_response.status_code == 200

    users = get_response.json()

    assert any(
        user["id"] == user_id
        and user["name"] == updated_data["name"]
        for user in users
    )


def test_delete_user():
    user_id, data = create_test_user()

    response = client.delete(
        "/api/v1/users/",
        params={"user_id": user_id},
    )

    assert response.status_code == 204

    get_response = client.get("/api/v1/users/")

    users = get_response.json()

    assert not any(
        user["id"] == user_id
        for user in users
    )

