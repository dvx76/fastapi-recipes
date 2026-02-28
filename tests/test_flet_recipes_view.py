from flet_app.api import ApiClient
from flet_app.state import AppState
from flet_app.views.recipes import RecipesView


def _build_view(state: AppState) -> RecipesView:
    return RecipesView(
        api=ApiClient(base_url="http://127.0.0.1:8000"),
        state=state,
        on_token_invalid=lambda: None,
        on_refresh_ingredients=lambda: None,
    )


def test_sync_ingredient_dropdown_sets_default_unit_for_first_item() -> None:
    state = AppState(
        ingredients=[
            {"id": 1, "name": "Flour", "default_unit": "g"},
            {"id": 2, "name": "Milk", "default_unit": "ml"},
        ]
    )
    view = _build_view(state)

    view._sync_ingredient_dropdown()

    assert view._ingredient_select.value == "1"
    assert view._unit.value == "g"
    assert callable(view._ingredient_select.on_select)


def test_on_ingredient_change_sets_default_unit_for_selected_item() -> None:
    state = AppState(
        ingredients=[
            {"id": 1, "name": "Flour", "default_unit": "g"},
            {"id": 2, "name": "Milk", "default_unit": "ml"},
        ]
    )
    view = _build_view(state)
    view._sync_ingredient_dropdown()
    view._ingredient_select.value = "2"

    view._on_ingredient_change(None)

    assert view._unit.value == "ml"
