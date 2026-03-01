
from dataclasses import dataclass
from typing import Any

import httpx


class ApiError(RuntimeError):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


@dataclass
class ApiClient:
    base_url: str
    token: str | None = None

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _raise_for_status(self, resp: httpx.Response) -> None:
        if 200 <= resp.status_code < 300:
            return
        detail = f"{resp.status_code} {resp.reason_phrase}"
        try:
            payload = resp.json()
            if isinstance(payload, dict) and "detail" in payload:
                detail = str(payload["detail"])
            else:
                detail = str(payload)
        except Exception:
            pass
        raise ApiError(resp.status_code, detail)

    def login(self, username: str, password: str) -> str:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.post(
                "/token",
                data={"username": username, "password": password},
                headers={"Accept": "application/json"},
            )
            self._raise_for_status(resp)
            payload = resp.json()
            self.token = payload["access_token"]
            return self.token

    def get_me(self) -> dict[str, Any]:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.get("/users/me", headers=self._headers())
            self._raise_for_status(resp)
            return resp.json()

    def list_recipes(self, search: str | None = None) -> list[dict[str, Any]]:
        params = {"search": search} if search else None
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.get("/api/recipes", params=params, headers=self._headers())
            self._raise_for_status(resp)
            return list(resp.json())

    def get_recipe(self, recipe_id: int) -> dict[str, Any]:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.get(f"/api/recipes/{recipe_id}", headers=self._headers())
            self._raise_for_status(resp)
            return resp.json()

    def create_recipe(self, payload: dict[str, Any]) -> dict[str, Any]:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.post(
                "/api/recipes",
                json=payload,
                headers={**self._headers(), "Content-Type": "application/json"},
            )
            self._raise_for_status(resp)
            return resp.json()

    def delete_recipe(self, recipe_id: int) -> None:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.delete(f"/api/recipes/{recipe_id}", headers=self._headers())
            self._raise_for_status(resp)
            return None

    def add_ingredient_to_recipe(self, recipe_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.post(
                f"/api/recipes/{recipe_id}/ingredients",
                json=payload,
                headers={**self._headers(), "Content-Type": "application/json"},
            )
            self._raise_for_status(resp)
            return resp.json()

    def list_ingredients(self) -> list[dict[str, Any]]:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.get("/api/ingredients", headers=self._headers())
            self._raise_for_status(resp)
            return list(resp.json())

    def create_ingredient(self, payload: dict[str, Any]) -> dict[str, Any]:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.post(
                "/api/ingredients",
                json=payload,
                headers={**self._headers(), "Content-Type": "application/json"},
            )
            self._raise_for_status(resp)
            return resp.json()

    def delete_ingredient(self, ingredient_id: int) -> None:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.delete(
                f"/api/ingredients/{ingredient_id}",
                headers=self._headers(),
            )
            self._raise_for_status(resp)
            return None

    def get_menu(self, label: str = "quick") -> dict[str, Any]:
        with httpx.Client(base_url=self.base_url) as client:
            resp = client.get(
                "/api/menu",
                params={"label": label},
                headers=self._headers(),
            )
            self._raise_for_status(resp)
            return resp.json()
