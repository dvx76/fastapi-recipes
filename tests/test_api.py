
import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def _clean_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("RECIPE_DB", f"sqlite:///{db_path}")
    yield


def _create_app():
    from app.main import create_app

    return create_app()


def _get_token(client: TestClient) -> str:
    resp = client.post("/token", data={"username": "alice", "password": "secret"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


def test_token_success():
    app = _create_app()
    client = TestClient(app)
    token = _get_token(client)
    assert isinstance(token, str)


def test_create_recipe_requires_auth():
    app = _create_app()
    client = TestClient(app)
    resp = client.post("/api/recipes", json={"title": "Pasta"})
    assert resp.status_code == 401


def test_create_recipe_success_with_token():
    app = _create_app()
    client = TestClient(app)
    token = _get_token(client)
    resp = client.post(
        "/api/recipes",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Pasta",
            "prep_time_minutes": 10,
            "difficulty": "easy",
        },
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Pasta"


def test_get_missing_recipe_returns_404():
    app = _create_app()
    client = TestClient(app)
    resp = client.get("/api/recipes/999999")
    assert resp.status_code == 404


def test_menu_default_label_filter():
    app = _create_app()
    client = TestClient(app)
    resp = client.get("/api/menu")
    assert resp.status_code == 200
    assert resp.json()["label"] == "quick"


def test_delete_ingredient_success_with_token():
    app = _create_app()
    client = TestClient(app)
    token = _get_token(client)

    created = client.post(
        "/api/ingredients",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Salt", "default_unit": "g"},
    )
    assert created.status_code == 200
    ingredient_id = created.json()["id"]

    resp = client.delete(
        f"/api/ingredients/{ingredient_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_delete_ingredient_in_use_returns_409():
    app = _create_app()
    client = TestClient(app)
    token = _get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    ingredient_resp = client.post(
        "/api/ingredients",
        headers=headers,
        json={"name": "Tomato", "default_unit": "g"},
    )
    assert ingredient_resp.status_code == 200
    ingredient_id = ingredient_resp.json()["id"]

    recipe_resp = client.post(
        "/api/recipes",
        headers=headers,
        json={
            "title": "Tomato Pasta",
            "prep_time_minutes": 10,
            "difficulty": "easy",
        },
    )
    assert recipe_resp.status_code == 200
    recipe_id = recipe_resp.json()["id"]

    add_resp = client.post(
        f"/api/recipes/{recipe_id}/ingredients",
        headers=headers,
        json={"ingredient_id": ingredient_id, "amount": 100, "unit": "g"},
    )
    assert add_resp.status_code == 200

    delete_resp = client.delete(f"/api/ingredients/{ingredient_id}", headers=headers)
    assert delete_resp.status_code == 409
    assert (
        delete_resp.json()["detail"]
        == "Ingredient can't be deleted because it's still used in recipes."
    )
