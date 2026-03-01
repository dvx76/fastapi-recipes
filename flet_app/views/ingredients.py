
import flet as ft

from flet_app.api import ApiClient, ApiError
from flet_app.state import AppState
from flet_app.widgets.ui import confirm_dialog, show_snack


class IngredientsView(ft.Column):
    def __init__(self, api: ApiClient, state: AppState, on_token_invalid, on_changed) -> None:
        super().__init__(expand=True, spacing=12)
        self._api = api
        self._state = state
        self._on_token_invalid = on_token_invalid
        self._on_changed = on_changed

        self._refresh_btn = ft.IconButton(icon=ft.Icons.REFRESH)
        self._refresh_btn.on_click = self._load

        self._new_btn = ft.FilledButton("New", icon=ft.Icons.ADD)
        self._new_btn.on_click = self._open_create
        self._list = ft.ListView(expand=True, spacing=8, padding=0)

        self.controls = [
            ft.Row(
                alignment=ft.MainAxisAlignment.END,
                controls=[self._refresh_btn, self._new_btn],
            ),
            self._list,
        ]

    def did_mount(self) -> None:
        # Called by the app after this control is attached to the page.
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
        try:
            self._state.ingredients = self._api.list_ingredients()
        except ApiError as e:
            self._handle_api_error(e)
            return
        except Exception as e:
            if self.page:
                show_snack(self.page, str(e), error=True)
            return

        self._render()
        self._on_changed()

    def _render(self) -> None:
        self._list.controls = []
        for ing in self._state.ingredients:
            subtitle = f"Default unit: {ing.get('default_unit', '')}"
            self._list.controls.append(
                ft.Container(
                    border_radius=12,
                    bgcolor=ft.Colors.SURFACE_CONTAINER,
                    padding=12,
                    content=ft.ListTile(
                        title=ft.Text(ing.get("name", ""), weight=ft.FontWeight.W_600),
                        subtitle=ft.Text(subtitle, color=ft.Colors.ON_SURFACE_VARIANT),
                        trailing=ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            tooltip="Delete ingredient",
                            on_click=lambda _, iid=ing["id"], name=ing.get("name", ""): self._confirm_delete_ingredient(
                                iid,
                                str(name),
                            ),
                        ),
                    ),
                )
            )
        if self.page:
            self.page.update()

    def _confirm_delete_ingredient(self, ingredient_id: int, name: str) -> None:
        page = self.page
        if page is None:
            return

        def _do_delete():
            self._delete_ingredient(ingredient_id)

        confirm_dialog(
            page,
            "Delete ingredient?",
            f"This will delete '{name}'.",
            _do_delete,
            confirm_text="Delete",
        )

    def _delete_ingredient(self, ingredient_id: int) -> None:
        page = self.page
        if page is None:
            return
        try:
            self._api.delete_ingredient(ingredient_id)
        except ApiError as e:
            self._handle_api_error(e)
            return
        show_snack(page, "Ingredient deleted")
        self._load(None)

    def _open_create(self, _):
        page = self.page
        if page is None:
            return

        name = ft.TextField(label="Name", autofocus=True)
        default_unit = ft.TextField(label="Default unit", value="g")

        def _close(_):
            dialog.open = False
            page.update()

        def _create(_):
            payload = {
                "name": (name.value or "").strip(),
                "default_unit": (default_unit.value or "").strip() or "g",
            }
            if len(payload["name"]) < 1:
                show_snack(page, "Name is required", error=True)
                return
            try:
                self._api.create_ingredient(payload)
            except ApiError as e:
                self._handle_api_error(e)
                return
            dialog.open = False
            page.update()
            show_snack(page, "Ingredient created")
            self._load(None)

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("New ingredient"),
            content=ft.Column(tight=True, width=380, controls=[name, default_unit]),
            actions=[
                ft.TextButton("Cancel", on_click=_close),
                ft.FilledButton("Create", on_click=_create),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()
