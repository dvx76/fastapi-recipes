from __future__ import annotations

import flet as ft


def main(page: ft.Page) -> None:
    page.title = "Flet Minimal"
    page.padding = 20
    page.add(
        ft.Container(
            expand=True,
            bgcolor=ft.Colors.AMBER_100,
            padding=20,
            content=ft.Text("If you see this, rendering works.", size=20),
        )
    )


if __name__ == "__main__":
    ft.run(main)

