from __future__ import annotations

import flet as ft

from flet_app.api import ApiClient, ApiError
from flet_app.widgets.ui import show_snack


class LoginView(ft.Column):
    def __init__(self, api: ApiClient, on_logged_in) -> None:
        super().__init__(expand=True)
        self._api = api
        self._on_logged_in = on_logged_in

        self._username = ft.TextField(
            label="Username",
            value="alice",
            autofocus=True,
            on_submit=self._submit,
            bgcolor=ft.Colors.WHITE,
        )
        self._password = ft.TextField(
            label="Password",
            value="secret",
            password=True,
            can_reveal_password=True,
            on_submit=self._submit,
            bgcolor=ft.Colors.WHITE,
        )
        self._btn = ft.FilledButton("Sign in", on_click=self._submit)

        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.controls = [
            ft.Container(
                expand=True,
                alignment=ft.Alignment(0, 0),
                content=ft.Container(
                    width=360,
                    padding=24,
                    border_radius=12,
                    bgcolor=ft.Colors.WHITE,
                    content=ft.Column(
                        tight=True,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        controls=[
                            ft.Text(
                                "Recipe Box",
                                size=24,
                                weight=ft.FontWeight.W_600,
                            ),
                            ft.Text(
                                "Sign in to create and edit recipes.",
                                color=ft.Colors.BLACK_54,
                            ),
                            ft.Container(height=12),
                            self._username,
                            self._password,
                            ft.Row(
                                alignment=ft.MainAxisAlignment.END,
                                controls=[self._btn],
                            ),
                            ft.Text(
                                "Hint: alice / secret",
                                size=12,
                                color=ft.Colors.BLACK_54,
                            ),
                        ],
                    ),
                ),
            )
        ]

    def _set_busy(self, busy: bool) -> None:
        self._btn.disabled = busy
        self._username.disabled = busy
        self._password.disabled = busy
        if self.page:
            self.page.update()

    def _submit(self, _):
        page = self.page
        if page is None:
            return

        username = (self._username.value or "").strip()
        password = self._password.value or ""
        if not username or not password:
            show_snack(page, "Enter username and password", error=True)
            return

        self._set_busy(True)
        try:
            self._api.login(username, password)
        except ApiError as e:
            show_snack(page, f"Login failed: {e.detail}", error=True)
            return
        except Exception as e:
            show_snack(page, f"Login failed: {e}", error=True)
            return
        finally:
            self._set_busy(False)

        show_snack(page, "Logged in")
        self._on_logged_in()
