"""Update / What's New dialog.

Two modes: the bundled changelog when the installed build is current, and
the feed's release notes with browser launch buttons when it is not.
"""

from __future__ import annotations

import flet as ft

from core import theme, tokens
from core.constants import APP_NAME, APP_VERSION, RELEASE_NOTES
from services.update_service import is_allowed_launch_url


def _launch(controller, url: str | None) -> None:
    if not url or not is_allowed_launch_url(url):
        return
    controller.page.run_task(controller.launch_url, url)


def _notes_column(controller, notes: str | tuple[str, ...]) -> ft.Control:
    page = controller.page
    if isinstance(notes, str):
        return ft.Markdown(
            notes,
            selectable=True,
            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
            on_tap_link=lambda event: _launch(controller, event.data),
        )
    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED,
                        size=tokens.ICON_SM,
                        color=theme.primary(page),
                    ),
                    ft.Text(
                        note,
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                        expand=True,
                    ),
                ],
                spacing=tokens.SPACE_SM,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
            for note in notes
        ],
        spacing=tokens.SPACE_SM,
    )


def show_update_dialog(controller, data: dict | None = None) -> None:
    page = controller.page
    is_update = bool(data)
    if is_update:
        title = data.get("title") or f"Version {data.get('version', '')} available"
        icon = (
            ft.Icons.CAMPAIGN_ROUNDED
            if data.get("type") == "announcement"
            else ft.Icons.ROCKET_LAUNCH_ROUNDED
        )
        content = ft.Column(
            controls=[
                ft.Text(
                    f"Version {data.get('version', '')} is available.",
                    size=tokens.FONT_MD,
                    color=theme.text(page),
                ),
                ft.Text(
                    "What's New",
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                ),
                _notes_column(controller, str(data.get("release_notes", ""))),
            ],
            spacing=tokens.SPACE_SM,
            tight=True,
        )
        actions = _update_actions(controller, data)
        modal = bool(data.get("mandatory"))
    else:
        title = "You're up to date"
        icon = ft.Icons.VERIFIED_ROUNDED
        content = ft.Column(
            controls=[
                ft.Text(
                    f"{APP_NAME} v{APP_VERSION} is the latest build.",
                    size=tokens.FONT_SM,
                    color=theme.text_dim(page),
                ),
                ft.Text(
                    "What's New",
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                ),
                _notes_column(controller, RELEASE_NOTES),
            ],
            spacing=tokens.SPACE_SM,
            tight=True,
        )
        actions = [
            ft.TextButton(
                "Check again",
                on_click=lambda _event: page.run_task(controller.check_updates_now),
            ),
            ft.FilledButton("Close", on_click=lambda _event: page.pop_dialog()),
        ]
        modal = False

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(icon, size=tokens.ICON_MD, color=theme.primary(page)),
                    ft.Text(
                        title,
                        size=tokens.FONT_LG,
                        weight=ft.FontWeight.BOLD,
                        color=theme.text(page),
                        expand=True,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
            content=content,
            actions=actions,
            modal=modal,
            scrollable=True,
        )
    )


def _update_actions(controller, data: dict) -> list[ft.Control]:
    page = controller.page
    buttons: list[ft.Control] = []
    play_url = data.get("playstore_url")
    github_url = data.get("github_url")
    is_mobile = bool(getattr(page.platform, "is_mobile", lambda: False)())
    if is_mobile and play_url:
        buttons.append(
            ft.FilledButton(
                "Google Play",
                icon=ft.Icons.SHOP_ROUNDED,
                on_click=lambda _event: _launch(controller, play_url),
            )
        )
    if github_url:
        buttons.append(
            ft.OutlinedButton(
                "Release page",
                icon=ft.Icons.DOWNLOAD_ROUNDED,
                on_click=lambda _event: _launch(controller, github_url),
            )
        )
    if not data.get("mandatory"):
        buttons.append(ft.TextButton("Later", on_click=lambda _event: controller.page.pop_dialog()))
    return buttons
