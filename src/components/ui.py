"""Small shared UI pieces used by every screen."""

from __future__ import annotations

import flet as ft

from core import theme, tokens


def fmt_bytes(value: int | None) -> str:
    if not value:
        return "—"
    size = float(value)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.0f} {unit}" if unit in ("B", "KB") else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def fmt_duration(seconds: float | None) -> str:
    if not seconds:
        return "—"
    total = int(seconds)
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def card(page: ft.Page, content: ft.Control, *, padding: int = tokens.SPACE_MD) -> ft.Control:
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=theme.surface(page),
        border=ft.Border.all(1, theme.border(page)),
        border_radius=tokens.RADIUS_MD,
    )


def section(page: ft.Page, title: str, subtitle: str | None = None) -> ft.Control:
    controls = [
        ft.Text(
            title.upper(),
            size=tokens.FONT_XS,
            weight=ft.FontWeight.BOLD,
            color=theme.text_dim(page),
        )
    ]
    if subtitle:
        controls.append(ft.Text(subtitle, size=tokens.FONT_XS, color=theme.text_dim(page)))
    return ft.Column(controls=controls, spacing=0)


def empty(page: ft.Page, title: str, body: str, action: ft.Control | None = None) -> ft.Control:
    controls: list[ft.Control] = [
        ft.Icon(ft.Icons.MOVIE_FILTER_OUTLINED, size=tokens.ICON_XXL, color=theme.text_dim(page)),
        ft.Text(title, size=tokens.FONT_LG, weight=ft.FontWeight.BOLD, color=theme.text(page)),
        ft.Text(
            body,
            size=tokens.FONT_SM,
            color=theme.text_dim(page),
            text_align=ft.TextAlign.CENTER,
        ),
    ]
    if action is not None:
        controls.append(action)
    return ft.Container(
        content=ft.Column(
            controls=controls,
            spacing=tokens.SPACE_SM,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=tokens.SPACE_XL,
        alignment=ft.Alignment.CENTER,
    )


def chip(page: ft.Page, text: str, color: str | None = None) -> ft.Control:
    tint = color or theme.primary(page)
    return ft.Container(
        content=ft.Text(
            text,
            size=tokens.FONT_XS,
            color=theme.text(page),
            no_wrap=True,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_SM, vertical=2),
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_CHIP, tint),
        border=ft.Border.all(1, ft.Colors.with_opacity(tokens.OPACITY_BORDER, tint)),
        border_radius=tokens.RADIUS_PILL,
    )


def field(
    page: ft.Page,
    label: str,
    value: str = "",
    *,
    hint: str | None = None,
    multiline: bool = False,
) -> ft.TextField:
    return ft.TextField(
        label=label,
        value=value,
        hint_text=hint,
        dense=True,
        text_size=tokens.FONT_SM,
        multiline=multiline,
        min_lines=3 if multiline else 1,
        max_lines=6 if multiline else 1,
        border_radius=tokens.RADIUS_SM,
    )
