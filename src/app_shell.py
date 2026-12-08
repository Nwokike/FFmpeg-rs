"""Application shell: brand header, verification body, footer."""

from __future__ import annotations

import flet as ft

from core import theme, tokens
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    ENGINE_VERSION,
    GITHUB_REPO,
)
from screens.verify import build_verify_screen
from services.engine_service import EngineService


def _header(page: ft.Page) -> ft.Control:
    return ft.Row(
        controls=[
            ft.Container(
                content=ft.Icon(
                    ft.Icons.MOVIE,
                    size=tokens.ICON_XL,
                    color=theme.primary(page),
                ),
                width=tokens.CONTROL_LG,
                height=tokens.CONTROL_LG,
                alignment=ft.Alignment.CENTER,
                bgcolor=theme.surface_alt(page),
                border_radius=tokens.RADIUS_MD,
            ),
            ft.Column(
                controls=[
                    ft.Text(
                        APP_NAME,
                        size=tokens.FONT_XXL,
                        weight=ft.FontWeight.BOLD,
                        color=theme.text(page),
                    ),
                    ft.Text(
                        "The Remade With Rust engine, in-process through PyO3",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                ],
                spacing=0,
                expand=True,
            ),
            ft.Container(
                content=ft.Text(
                    f"v{APP_VERSION}",
                    size=tokens.FONT_XS,
                    weight=ft.FontWeight.BOLD,
                    color=theme.primary(page),
                ),
                padding=ft.Padding.symmetric(
                    horizontal=tokens.SPACE_SM,
                    vertical=tokens.SPACE_XS,
                ),
                bgcolor=theme.surface_alt(page),
                border_radius=tokens.RADIUS_PILL,
            ),
        ],
        spacing=tokens.SPACE_MD,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def _engine_strip(page: ft.Page) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(ft.Icons.MEMORY, size=tokens.ICON_XS, color=theme.ok(page)),
                ft.Text(
                    f"remade-ffmpeg {ENGINE_VERSION}",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                ),
                ft.Container(width=tokens.SPACE_XS),
                ft.Icon(ft.Icons.CODE, size=tokens.ICON_XS, color=theme.text_dim(page)),
                ft.Text(
                    "PyO3 extension · no subprocess",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                ),
            ],
            spacing=tokens.SPACE_XS,
        ),
        padding=ft.Padding.symmetric(
            horizontal=tokens.SPACE_MD,
            vertical=tokens.SPACE_SM,
        ),
        bgcolor=theme.surface(page),
        border_radius=tokens.RADIUS_MD,
        border=ft.Border.all(1, theme.border(page)),
    )


def build_shell(page: ft.Page, service: EngineService) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            controls=[
                _header(page),
                _engine_strip(page),
                build_verify_screen(page, service),
                ft.Text(
                    f"{GITHUB_REPO} · build {APP_BUILD_NUMBER}",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                    selectable=True,
                ),
            ],
            spacing=tokens.SPACE_LG,
            expand=True,
        ),
        padding=ft.Padding.only(
            left=tokens.SPACE_LG,
            top=tokens.SPACE_LG,
            right=tokens.SPACE_LG,
            bottom=tokens.SPACE_MD,
        ),
        bgcolor=theme.bg(page),
        expand=True,
    )
