"""Shared UI primitives.

Screens compose these instead of rebuilding cards, chips and headers. The
older helpers (`card`, `section`, `empty`, `chip`, `field`) are kept so the
remaining screens keep working while they are migrated to the new scaffold.
"""

from __future__ import annotations

import flet as ft

from core import theme, tokens


# ── Formatting ──────────────────────────────────────────────────────────────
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
    if not seconds or seconds <= 0:
        return "—"
    total = round(seconds)
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def fmt_bitrate(bits_per_second: int | None) -> str:
    if not bits_per_second:
        return "—"
    if bits_per_second >= 1_000_000:
        return f"{bits_per_second / 1_000_000:.1f} Mbps"
    return f"{bits_per_second / 1000:.0f} kbps"


def fmt_fps(fps: float | None) -> str:
    if not fps:
        return "—"
    return f"{fps:.1f} fps" if fps < 100 else f"{fps:.0f} fps"


# ── Surfaces ────────────────────────────────────────────────────────────────
def card(
    page: ft.Page,
    content: ft.Control,
    *,
    padding: int = tokens.CARD_PADDING,
    on_click=None,
    raised: bool = False,
    color: str | None = None,
) -> ft.Control:
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=color or (theme.surface_raised(page) if raised else theme.surface_card(page)),
        border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
        border_radius=tokens.RADIUS_CARD,
        shadow=theme.card_shadow(page) if raised else None,
        ink=on_click is not None,
        on_click=on_click,
    )


def glass_card(page: ft.Page, content: ft.Control, *, padding: int = tokens.CARD_PADDING):
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=ft.Colors.with_opacity(0.55, theme.surface(page)),
        border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
        border_radius=tokens.RADIUS_CARD,
    )


def section(page: ft.Page, title: str, subtitle: str | None = None) -> ft.Control:
    controls: list[ft.Control] = [
        ft.Text(
            title.upper(),
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_700,
            color=theme.text_faint(page),
        )
    ]
    if subtitle:
        controls.append(ft.Text(subtitle, size=tokens.FONT_XS, color=theme.text_faint(page)))
    return ft.Column(controls=controls, spacing=2, tight=True)


def section_header(
    page: ft.Page,
    title: str,
    subtitle: str | None = None,
    *,
    action: ft.Control | None = None,
) -> ft.Control:
    left: list[ft.Control] = [
        ft.Text(
            title,
            size=tokens.FONT_LG,
            weight=ft.FontWeight.W_700,
            color=theme.text(page),
        )
    ]
    if subtitle:
        left.append(ft.Text(subtitle, size=tokens.FONT_XS, color=theme.text_dim(page)))
    return ft.Row(
        controls=[
            ft.Column(controls=left, spacing=2, expand=True, tight=True),
            *([action] if action is not None else []),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def divider(page: ft.Page, *, vertical_padding: int = 0) -> ft.Control:
    return ft.Container(
        height=tokens.HAIRLINE,
        bgcolor=theme.border(page),
        margin=ft.Margin.symmetric(vertical=vertical_padding),
    )


# ── Atoms ───────────────────────────────────────────────────────────────────
def chip(page: ft.Page, text: str, color: str | None = None) -> ft.Control:
    tint = color or theme.primary(page)
    return ft.Container(
        content=ft.Text(
            text,
            size=tokens.FONT_XXS,
            color=theme.text(page),
            no_wrap=True,
        ),
        padding=ft.Padding.symmetric(
            horizontal=tokens.CHIP_PADDING_H, vertical=tokens.CHIP_PADDING_V
        ),
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_CHIP, tint),
        border=ft.Border.all(tokens.HAIRLINE, ft.Colors.with_opacity(tokens.OPACITY_BORDER, tint)),
        border_radius=tokens.RADIUS_PILL,
    )


def stat(page: ft.Page, label: str, value: str, color: str | None = None) -> ft.Control:
    return ft.Column(
        controls=[
            ft.Text(
                value,
                size=tokens.FONT_MD,
                weight=ft.FontWeight.W_600,
                color=color or theme.text(page),
                no_wrap=True,
            ),
            ft.Text(label, size=tokens.FONT_XXS, color=theme.text_dim(page), no_wrap=True),
        ],
        spacing=1,
        tight=True,
    )


def icon_tile(
    page: ft.Page,
    icon: ft.IconData,
    *,
    color: str | None = None,
    size: int = tokens.ICON_MD,
    box: int = 40,
) -> ft.Control:
    tint = color or theme.primary(page)
    return ft.Container(
        content=ft.Icon(icon, size=size, color=tint),
        width=box,
        height=box,
        border_radius=tokens.RADIUS_SM,
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, tint),
        alignment=ft.Alignment.CENTER,
    )


def kv(page: ft.Page, label: str, value: str, *, selectable: bool = False) -> ft.Control:
    return ft.Row(
        controls=[
            ft.Text(
                label,
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
                width=112,
                no_wrap=True,
            ),
            ft.Text(
                value,
                size=tokens.FONT_XS,
                color=theme.text(page),
                expand=True,
                selectable=selectable,
            ),
        ],
        spacing=tokens.SPACE_SM,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )


def primary_button(
    page: ft.Page,
    text: str,
    *,
    icon: ft.IconData | None = None,
    on_click=None,
    disabled: bool = False,
    expand: bool = False,
) -> ft.Control:
    return ft.FilledButton(
        text,
        icon=icon,
        on_click=on_click,
        disabled=disabled,
        height=tokens.BUTTON_H,
        expand=expand,
        style=ft.ButtonStyle(
            bgcolor=theme.primary(page),
            color=theme.on_primary(page),
            shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_MD),
            padding=ft.Padding.symmetric(horizontal=tokens.SPACE_XL),
            elevation=0,
        ),
    )


def secondary_button(
    page: ft.Page,
    text: str,
    *,
    icon: ft.IconData | None = None,
    on_click=None,
    disabled: bool = False,
    expand: bool = False,
) -> ft.Control:
    return ft.OutlinedButton(
        text,
        icon=icon,
        on_click=on_click,
        disabled=disabled,
        height=tokens.BUTTON_H,
        expand=expand,
        style=ft.ButtonStyle(
            color=theme.text(page),
            side=ft.BorderSide(tokens.HAIRLINE, theme.border_strong(page)),
            shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_MD),
            padding=ft.Padding.symmetric(horizontal=tokens.SPACE_XL),
        ),
    )


def icon_button(
    page: ft.Page,
    icon: ft.IconData,
    *,
    tooltip: str | None = None,
    on_click=None,
    color: str | None = None,
    size: int = tokens.ICON_MD,
) -> ft.Control:
    return ft.IconButton(
        icon=icon,
        icon_size=size,
        icon_color=color or theme.text(page),
        tooltip=tooltip,
        on_click=on_click,
    )


# ── States ──────────────────────────────────────────────────────────────────
def empty(
    page: ft.Page,
    title: str,
    body: str,
    action: ft.Control | None = None,
    *,
    icon: ft.IconData = ft.Icons.MOVIE_FILTER_OUTLINED,
) -> ft.Control:
    controls: list[ft.Control] = [
        ft.Container(
            content=ft.Icon(icon, size=tokens.ICON_XXL, color=theme.primary(page)),
            width=84,
            height=84,
            border_radius=tokens.RADIUS_2XL,
            bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
            alignment=ft.Alignment.CENTER,
        ),
        ft.Text(
            title,
            size=tokens.FONT_XL,
            weight=ft.FontWeight.W_700,
            color=theme.text(page),
            text_align=ft.TextAlign.CENTER,
        ),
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
            spacing=tokens.SPACE_MD,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_XL, vertical=tokens.SPACE_3XL),
        alignment=ft.Alignment.CENTER,
    )


def loading(page: ft.Page, message: str = "Loading…") -> ft.Control:
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.ProgressRing(
                    width=28,
                    height=28,
                    stroke_width=3,
                    color=theme.primary(page),
                ),
                ft.Text(message, size=tokens.FONT_SM, color=theme.text_dim(page)),
            ],
            spacing=tokens.SPACE_MD,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=tokens.SPACE_3XL,
        alignment=ft.Alignment.CENTER,
    )


def error_box(page: ft.Page, message: str, *, on_retry=None) -> ft.Control:
    return card(
        page,
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ERROR_OUTLINE, color=theme.danger(page)),
                        ft.Text(
                            "Something went wrong",
                            size=tokens.FONT_SM,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(page),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                ),
                ft.Text(
                    message,
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                    selectable=True,
                ),
                *(
                    [
                        ft.TextButton(
                            "Try again",
                            icon=ft.Icons.REFRESH_ROUNDED,
                            on_click=on_retry,
                        )
                    ]
                    if on_retry is not None
                    else []
                ),
            ],
            spacing=tokens.SPACE_SM,
        ),
        color=ft.Colors.with_opacity(0.06, theme.danger(page)),
    )


# ── Fields ──────────────────────────────────────────────────────────────────
def field(
    page: ft.Page,
    label: str,
    value: str = "",
    *,
    hint: str | None = None,
    multiline: bool = False,
    keyboard_type: ft.KeyboardType | None = None,
) -> ft.TextField:
    return ft.TextField(
        label=label,
        value=value,
        hint_text=hint,
        dense=False,
        text_size=tokens.FONT_SM,
        multiline=multiline,
        min_lines=3 if multiline else 1,
        max_lines=6 if multiline else 1,
        border=ft.OutlineInputBorder(border_radius=tokens.RADIUS_INPUT),
        keyboard_type=keyboard_type,
        content_padding=ft.Padding.symmetric(horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_SM),
    )


def switch_row(
    page: ft.Page,
    title: str,
    subtitle: str | None,
    value: bool,
    on_change,
) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=tokens.FONT_SM,
                            weight=ft.FontWeight.W_500,
                            color=theme.text(page),
                        ),
                        *(
                            [
                                ft.Text(
                                    subtitle,
                                    size=tokens.FONT_XXS,
                                    color=theme.text_dim(page),
                                )
                            ]
                            if subtitle
                            else []
                        ),
                    ],
                    spacing=1,
                    expand=True,
                ),
                ft.Switch(value=value, on_change=on_change),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=tokens.SPACE_MD,
        ),
        padding=ft.Padding.symmetric(vertical=tokens.SPACE_SM),
    )


# ── Layout ──────────────────────────────────────────────────────────────────
def screen(
    page: ft.Page,
    controls: list[ft.Control],
    *,
    spacing: int = tokens.SECTION_GAP,
    padding: int = tokens.SCREEN_PADDING,
    bottom_padding: int = tokens.NAV_BAR_CLEARANCE,
) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            controls=[
                *controls,
                ft.Container(height=bottom_padding),
            ],
            spacing=spacing,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
        padding=ft.Padding.only(left=padding, right=padding, top=padding),
        expand=True,
    )


def action_bar(
    page: ft.Page,
    controls: list[ft.Control],
    *,
    summary: ft.Control | None = None,
) -> ft.Control:
    """Sticky-looking action area used at the bottom of tool screens."""
    body: list[ft.Control] = []
    if summary is not None:
        body.append(summary)
    body.append(
        ft.Row(
            controls=controls,
            spacing=tokens.SPACE_SM,
            wrap=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )
    return ft.Container(
        content=ft.Column(controls=body, spacing=tokens.SPACE_SM, tight=True),
        padding=ft.Padding.only(top=tokens.SPACE_MD),
    )


def clamp_text(value: str | None, limit: int = 120) -> str:
    text = (value or "").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"
