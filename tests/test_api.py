from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(autouse=True)
def _clean_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("RECIPE_DB", f"sqlite:///{db_path}")
    yield


def _get_token(client: TestClient) -> str:
    resp = client.post("/token", data={"username": "alice", "password": "secret"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


def test_token_success():
    app = create_app()
    client = TestClient(app)
    token = _get_token(client)
    assert isinstance(token, str)


def test_create_recipe_requires_auth():
    app = create_app()
    client = TestClient(app)
    resp = client.post("/api/recipes", json={"title": "Pasta"})
    assert resp.status_code == 401


def test_create_recipe_success_with_token():
    app = create_app()
    client = TestClient(app)
    token = _get_token(client)
    resp = client.post(
        "/api/recipes",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Pasta",
            "prep_time_minutes": 10,
            "difficulty": "easy",
            "allergens": "gluten",
        },
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Pasta"


def test_get_missing_recipe_returns_404():
    app = create_app()
    client = TestClient(app)
    resp = client.get("/api/recipes/999999")
    assert resp.status_code == 404


def test_menu_default_label_filter():
    app = create_app()
    client = TestClient(app)
    resp = client.get("/api/menu")
    assert resp.status_code == 200
    assert resp.json()["label"] == "quick"
