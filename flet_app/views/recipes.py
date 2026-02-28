
from typing import Any

import flet as ft

from flet_app.api import ApiClient, ApiError
from flet_app.state import AppState
from flet_app.widgets.ui import confirm_dialog, show_snack


class RecipesView(ft.Column):
    def __init__(
        self,
        api: ApiClient,
        state: AppState,
        on_token_invalid,
        on_refresh_ingredients,
    ) -> None:
        super().__init__(expand=True, spacing=12)
        self._api = api
        self._state = state
        self._on_token_invalid = on_token_invalid
        self._on_refresh_ingredients = on_refresh_ingredients

        self._search = ft.TextField(
            hint_text="Search recipes",
            prefix_icon=ft.Icons.SEARCH,
            on_submit=self._load,
            expand=True,
        )
        self._refresh_btn = ft.IconButton(icon=ft.Icons.REFRESH)
        self._refresh_btn.on_click = self._load

        self._new_btn = ft.FilledButton("New", icon=ft.Icons.ADD)
        self._new_btn.on_click = self._open_create

        self._list = ft.ListView(expand=True, spacing=8, padding=0)
        self._detail = ft.Column(spacing=8)
        self._detail_host = ft.Container(
            padding=12,
            border_radius=12,
            bgcolor=ft.Colors.WHITE,
            content=self._detail,
        )

        self._ingredient_select = ft.Dropdown(label="Ingredient")
        self._ingredient_select.on_select = self._on_ingredient_change
        self._amount = ft.TextField(
            label="Amount", keyboard_type=ft.KeyboardType.NUMBER
        )
        self._unit = ft.TextField(label="Unit", value="g")
        self._add_btn = ft.FilledTonalButton("Add", icon=ft.Icons.ADD)
        self._add_btn.on_click = self._add_ingredient

        self.controls = [
            ft.Row(
                controls=[
                    self._search,
                    self._refresh_btn,
                    self._new_btn,
                ]
            ),
            ft.Row(
                expand=True,
                spacing=12,
                controls=[
                    ft.Container(expand=2, content=self._list),
                    ft.Container(expand=3, content=self._detail_host),
                ],
            ),
        ]

    def did_mount(self) -> None:
        self._sync_ingredient_dropdown()
        self._load(None)

    def _sync_ingredient_dropdown(self) -> None:
        # Flet 0.80.x dropdown options use `key` as the value and `text` as label.
        self._ingredient_select.options = [
            ft.dropdown.Option(key=str(i["id"]), text=str(i["name"]))
            for i in self._state.ingredients
        ]
        if self._state.ingredients and not self._ingredient_select.value:
            self._ingredient_select.value = str(self._state.ingredients[0]["id"])
        self._set_default_unit_for_selected_ingredient()
        # Only update if attached to a page.
        try:
            page = self.page
        except RuntimeError:
            return
        page.update()

    def _set_default_unit_for_selected_ingredient(self) -> None:
        if not self._ingredient_select.value:
            return
        selected_ingredient = next(
            (
                ingredient
                for ingredient in self._state.ingredients
                if str(ingredient.get("id")) == str(self._ingredient_select.value)
            ),
            None,
        )
        if selected_ingredient is None:
            return
        self._unit.value = str(selected_ingredient.get("default_unit") or "g")

    def _on_ingredient_change(self, _) -> None:
        self._set_default_unit_for_selected_ingredient()
        try:
            page = self.page
        except RuntimeError:
            return
        page.update()

    def _handle_api_error(self, e: ApiError) -> None:
        page = self.page
        if page is None:
            return
        if e.status_code == 401:
            show_snack(page, "Session expired. Please log in again.", error=True)
            self._on_token_invalid()
        else:
            show_snack(page, e.detail, error=True)

    def _load(self, _):
        try:
            search = (self._search.value or "").strip() or None
            self._state.recipes = self._api.list_recipes(search=search)
        except ApiError as e:
            self._handle_api_error(e)
            return
        except Exception as e:
            if self.page:
                show_snack(self.page, str(e), error=True)
            return

        self._render_list()
        if self.page:
            self.page.update()

    def _render_list(self) -> None:
        self._list.controls = []
        for recipe in self._state.recipes:
            title = recipe.get("title") or "(untitled)"
            subtitle = f"{recipe.get('difficulty', '')} • {recipe.get('prep_time_minutes', 0)} min"
            self._list.controls.append(
                ft.Container(
                    border_radius=12,
                    bgcolor=ft.Colors.SURFACE_CONTAINER,
                    padding=12,
                    content=ft.ListTile(
                        title=ft.Text(title, weight=ft.FontWeight.W_600),
                        subtitle=ft.Text(subtitle, color=ft.Colors.ON_SURFACE_VARIANT),
                        on_click=lambda e, rid=recipe["id"]: self._select(rid),
                    ),
                )
            )

        if self._state.selected_recipe:
            selected_id = self._state.selected_recipe.get("id")
            if selected_id and not any(
                r.get("id") == selected_id for r in self._state.recipes
            ):
                self._state.selected_recipe = None
                self._render_detail()

    def _select(self, recipe_id: int) -> None:
        try:
            self._state.selected_recipe = self._api.get_recipe(recipe_id)
        except ApiError as e:
            self._handle_api_error(e)
            return
        self._render_detail()
        if self.page:
            self.page.update()

    def _render_detail(self) -> None:
        self._detail.controls = []
        recipe = self._state.selected_recipe
        if not recipe:
            self._detail.controls.append(
                ft.Text("Select a recipe", color=ft.Colors.ON_SURFACE_VARIANT)
            )
            return

        self._detail.controls.extend(
            [
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            recipe.get("title", ""),
                            size=20,
                            weight=ft.FontWeight.W_600,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            tooltip="Delete recipe",
                            on_click=self._confirm_delete,
                        ),
                    ],
                ),
                ft.Text(
                    recipe.get("description") or "", color=ft.Colors.ON_SURFACE_VARIANT
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        ft.Chip(
                            label=ft.Text(f"Difficulty: {recipe.get('difficulty', '')}")
                        ),
                        ft.Chip(
                            label=ft.Text(
                                f"Prep: {recipe.get('prep_time_minutes', 0)} min"
                            )
                        ),
                    ],
                ),
                ft.Divider(),
                ft.Text("Ingredients", size=16, weight=ft.FontWeight.W_600),
            ]
        )

        ingredients: list[dict[str, Any]] = recipe.get("ingredients") or []
        if not ingredients:
            self._detail.controls.append(
                ft.Text("No ingredients yet", color=ft.Colors.ON_SURFACE_VARIANT)
            )
        else:
            for ri in ingredients:
                ing = ri.get("ingredient") or {}
                self._detail.controls.append(
                    ft.Text(
                        f"• {ing.get('name', '')} — {ri.get('amount', '')} {ri.get('unit', '')}"
                    )
                )

        self._detail.controls.extend(
            [
                ft.Divider(),
                ft.Text("Add ingredient", size=16, weight=ft.FontWeight.W_600),
                self._ingredient_select,
                ft.Row(
                    controls=[
                        ft.Container(expand=True, content=self._amount),
                        ft.Container(expand=True, content=self._unit),
                    ]
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    controls=[self._add_btn],
                ),
            ]
        )

    def _confirm_delete(self, _):
        page = self.page
        recipe = self._state.selected_recipe
        if page is None or recipe is None:
            return

        def _do_delete():
            self._delete_recipe(recipe["id"])

        confirm_dialog(
            page,
            "Delete recipe?",
            f"This will delete '{recipe.get('title', '')}'.",
            _do_delete,
            confirm_text="Delete",
        )

    def _delete_recipe(self, recipe_id: int) -> None:
        if not self.page:
            return
        try:
            self._api.delete_recipe(recipe_id)
        except ApiError as e:
            self._handle_api_error(e)
            return
        show_snack(self.page, "Recipe deleted")
        self._state.selected_recipe = None
        self._render_detail()
        self._load(None)

    def _add_ingredient(self, _):
        page = self.page
        recipe = self._state.selected_recipe
        if page is None or recipe is None:
            return

        if not self._state.ingredients:
            show_snack(page, "Load ingredients first", error=True)
            return

        if not self._ingredient_select.value:
            show_snack(page, "Select an ingredient", error=True)
            return
        try:
            ingredient_id = int(self._ingredient_select.value)
            amount = float((self._amount.value or "").strip())
            unit = (self._unit.value or "").strip()
        except Exception:
            show_snack(page, "Enter valid amount and unit", error=True)
            return
        if amount <= 0 or not unit:
            show_snack(page, "Amount must be > 0 and unit required", error=True)
            return

        try:
            self._state.selected_recipe = self._api.add_ingredient_to_recipe(
                recipe_id=recipe["id"],
                payload={
                    "ingredient_id": ingredient_id,
                    "amount": amount,
                    "unit": unit,
                },
            )
        except ApiError as e:
            self._handle_api_error(e)
            return
        except Exception as e:
            show_snack(page, f"Unexpected error: {e}", error=True)
            return

        self._render_detail()
        show_snack(page, "Ingredient added")
        self._amount.value = ""
        if self.page:
            self.page.update()

    def _open_create(self, _):
        page = self.page
        if page is None:
            return

        title = ft.TextField(label="Title", autofocus=True)
        description = ft.TextField(label="Description", multiline=True)
        prep = ft.TextField(
            label="Prep time (minutes)", value="0", keyboard_type=ft.KeyboardType.NUMBER
        )
        difficulty = ft.Dropdown(
            label="Difficulty",
            value="easy",
            options=[
                ft.dropdown.Option("easy", "easy"),
                ft.dropdown.Option("medium", "medium"),
                ft.dropdown.Option("hard", "hard"),
            ],
        )

        def _close(_):
            dialog.open = False
            page.update()

        def _create(_):
            payload = {
                "title": (title.value or "").strip(),
                "description": (description.value or "").strip() or None,
                "prep_time_minutes": int(prep.value or "0"),
                "difficulty": difficulty.value or "easy",
            }
            if len(payload["title"]) < 3:
                show_snack(page, "Title must be at least 3 characters", error=True)
                return
            try:
                recipe = self._api.create_recipe(payload)
            except ApiError as e:
                self._handle_api_error(e)
                return
            dialog.open = False
            page.update()
            show_snack(page, "Recipe created")
            self._load(None)
            self._state.selected_recipe = recipe
            self._render_detail()
            self.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("New recipe"),
            content=ft.Column(
                tight=True,
                width=380,
                controls=[title, description, prep, difficulty],
            ),
            actions=[
                ft.TextButton("Cancel", on_click=_close),
                ft.FilledButton("Create", on_click=_create),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    def refresh_ingredient_dropdown(self) -> None:
        self._sync_ingredient_dropdown()

        self._render_detail()
