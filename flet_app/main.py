from __future__ import annotations

import os

import flet as ft

from flet_app.api import ApiClient
from flet_app.state import AppState
from flet_app.views.ingredients import IngredientsView
from flet_app.views.login import LoginView
from flet_app.views.menu import MenuView
from flet_app.views.recipes import RecipesView
from flet_app.widgets.ui import show_snack


def main(page: ft.Page) -> None:
    page.title = "Recipe Box"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO, use_material3=True)
    page.window_width = 400
    page.window_height = 760
    page.window_min_width = 360
    page.window_min_height = 640
    page.padding = 16
    page.bgcolor = ft.Colors.SURFACE

    base_url = os.getenv("RECIPE_API_BASE_URL", "http://127.0.0.1:8000")
    api = ApiClient(base_url=base_url)
    state = AppState()

    # Root container for swapping views without touching `page.controls`.
    root = ft.Container(expand=True)
    page.add(root)

    page.floating_action_button = None

    def _set_root(control: ft.Control) -> None:
        root.content = control
        page.update()

    def _logout() -> None:
        api.token = None
        state.token = None
        state.selected_recipe = None
        show_snack(page, "Logged out")
        _show_login()

    def _on_token_invalid() -> None:
        api.token = None
        state.token = None
        _show_login()

    def _on_ingredients_changed() -> None:
        recipes_view.refresh_ingredient_dropdown()

    def _show_login() -> None:
        page.appbar = None
        page.navigation_bar = None
        _set_root(LoginView(api=api, on_logged_in=_show_main))

    def _show_main() -> None:
        state.token = api.token
        page.appbar = ft.AppBar(
            title=ft.Text("Recipe Box"),
            actions=[
                ft.IconButton(icon=ft.Icons.LOGOUT, tooltip="Logout", on_click=lambda _: _logout()),
            ],
        )

        page.navigation_bar = nav

        # Prime ingredients so the Recipes "Add ingredient" dropdown is populated
        # the first time a recipe is selected.
        try:
            state.ingredients = api.list_ingredients()
        except Exception:
            state.ingredients = []

        nav.selected_index = 0
        _set_root(main_view)
        recipes_view.refresh_ingredient_dropdown()
        recipes_view.did_mount()

    def _on_tab_change(e: ft.ControlEvent) -> None:
        idx = e.control.selected_index
        if idx == 0:
            body.content = recipes_view
            recipes_view._load(None)  # noqa: SLF001
        elif idx == 1:
            body.content = ingredients_view
            page.update()
            ingredients_view.did_mount()
        else:
            body.content = menu_view
            page.update()
            menu_view.did_mount()
        page.update()

    recipes_view = RecipesView(
        api=api,
        state=state,
        on_token_invalid=_on_token_invalid,
        on_refresh_ingredients=_on_ingredients_changed,
    )
    ingredients_view = IngredientsView(
        api=api,
        state=state,
        on_token_invalid=_on_token_invalid,
        on_changed=_on_ingredients_changed,
    )
    menu_view = MenuView(api=api, state=state, on_token_invalid=_on_token_invalid)

    nav = ft.NavigationBar(
        selected_index=0,
        on_change=_on_tab_change,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.MENU_BOOK, label="Recipes"),
            ft.NavigationBarDestination(icon=ft.Icons.LIST_ALT, label="Ingredients"),
            ft.NavigationBarDestination(icon=ft.Icons.CALENDAR_MONTH, label="Menu"),
        ],
    )
    body = ft.Container(expand=True, content=recipes_view)
    main_view = ft.Column(expand=True, spacing=0, controls=[body])
    page.navigation_bar = nav

    _show_login()

if __name__ == "__main__":
    ft.run(main)
