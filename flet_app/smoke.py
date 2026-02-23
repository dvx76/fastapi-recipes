from __future__ import annotations

"""Non-GUI smoke tests for the Flet app.

Run:

    uv run python -m flet_app.smoke

This avoids launching a desktop window during iteration.
"""

import os

from flet_app.api import ApiClient
from flet_app.views.login import LoginView
from flet_app.views.recipes import RecipesView
from flet_app.views.ingredients import IngredientsView
from flet_app.views.menu import MenuView
from flet_app.state import AppState


def main() -> None:
    base_url = os.getenv("RECIPE_API_BASE_URL", "http://127.0.0.1:8000")
    api = ApiClient(base_url=base_url)
    state = AppState()

    # Ensure views construct without needing a real ft.Page.
    LoginView(api=api, on_logged_in=lambda: None)
    recipes = RecipesView(api=api, state=state, on_token_invalid=lambda: None, on_refresh_ingredients=lambda: None)
    IngredientsView(api=api, state=state, on_token_invalid=lambda: None, on_changed=lambda: None)
    MenuView(api=api, state=state, on_token_invalid=lambda: None)

    # Ensure common methods don't explode when offline.
    assert recipes.controls, "Recipes view should have controls"

    print("OK: views construct")


if __name__ == "__main__":
    main()

