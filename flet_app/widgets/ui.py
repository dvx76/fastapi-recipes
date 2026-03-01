
import flet as ft


def show_snack(page: ft.Page, message: str, *, error: bool = False) -> None:
    snack = ft.SnackBar(
        content=ft.Text(message),
        bgcolor=ft.Colors.ERROR if error else ft.Colors.PRIMARY_CONTAINER,
        show_close_icon=True,
    )
    page.overlay.append(snack)
    snack.open = True
    page.update()


def confirm_dialog(
    page: ft.Page,
    title: str,
    message: str,
    on_confirm,
    confirm_text: str = "Confirm",
    cancel_text: str = "Cancel",
) -> None:
    dialog: ft.AlertDialog | None = None

    def _close(_):
        if dialog is None:
            return
        dialog.open = False
        page.update()

    def _confirm(_):
        if dialog is None:
            return
        dialog.open = False
        page.update()
        on_confirm()

    dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text(title),
        content=ft.Text(message),
        actions=[
            ft.TextButton(cancel_text, on_click=_close),
            ft.FilledButton(confirm_text, on_click=_confirm),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.overlay.append(dialog)
    dialog.open = True
    page.update()
