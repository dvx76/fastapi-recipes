from __future__ import annotations

import flet as ft

from flet_app.api import ApiClient, ApiError
from flet_app.state import AppState
from flet_app.widgets.ui import show_snack


class MenuView(ft.Column):
    def __init__(self, api: ApiClient, state: AppState, on_token_invalid) -> None:
        super().__init__(expand=True, spacing=12)
        self._api = api
        self._state = state
        self._on_token_invalid = on_token_invalid

        self._label = ft.TextField(label="Label", value="quick", expand=True)
        self._load_btn = ft.FilledButton("Load", icon=ft.Icons.DOWNLOAD)
        self._load_btn.on_click = self._load
        self._list = ft.ListView(expand=True, spacing=8, padding=0)

        self.controls = [
            ft.Row(controls=[self._label, self._load_btn]),
            self._list,
        ]

    def did_mount(self) -> None:
        self._load(None)

    def _handle_api_error(self, e: ApiError) -> None:
        if not self.page:
            return
        if e.status_code == 401:
            show_snack(self.page, "Session expired. Please log in again.", error=True)
            self._on_token_invalid()
        else:
            show_snack(self.page, e.detail, error=True)

    def _load(self, _):
        label = (self._label.value or "quick").strip() or "quick"
        try:
            self._state.menu = self._api.get_menu(label=label)
        except ApiError as e:
            self._handle_api_error(e)
            return
        except Exception as e:
            if self.page:
                show_snack(self.page, str(e), error=True)
            return

        self._render()

    def _render(self) -> None:
        self._list.controls = []
        menu = self._state.menu or {"label": (self._label.value or "quick"), "items": []}
        items = menu.get("items") or []
        if not items:
            self._list.controls.append(
                ft.Text("No menu items", color=ft.Colors.ON_SURFACE_VARIANT)
            )
        else:
            for item in items:
                day = item.get("day", "")
                recipe_id = item.get("recipe_id", "")
                self._list.controls.append(
                    ft.Container(
                        border_radius=12,
                        bgcolor=ft.Colors.SURFACE_CONTAINER,
                        padding=12,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(day, weight=ft.FontWeight.W_600),
                                ft.Text(f"Recipe #{recipe_id}", color=ft.Colors.ON_SURFACE_VARIANT),
                            ],
                        ),
                    )
                )

        if self.page:
            self.page.update()
