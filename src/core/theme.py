"""House theme: FFmpeg green, Material 3 light and dark palettes."""

from __future__ import annotations

import flet as ft

PRIMARY = "#00C151"  # exact icon green
PRIMARY_DARK = "#007A33"  # light-mode controls: 5.48:1 on white
PRIMARY_LIGHT = "#5BE38C"
PRIMARY_CONTAINER_DARK = "#0C3A20"
PRIMARY_CONTAINER_LIGHT = "#D9FBE6"

KIRI_LIGHT_BG = "#FAFAFA"
KIRI_LIGHT_2 = "#F3F4F6"
KIRI_DARK_BG = "#0F1114"
KIRI_DARK_2 = "#1A1E24"

ACCENT_BLUE = "#3B82F6"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"
ACCENT_CYAN = "#06B6D4"
ACCENT_PURPLE = "#8B5CF6"

SURFACE_CARD_DARK = "#242930"
SURFACE_CARD_LIGHT = "#E5E7EB"
BORDER_DARK = "#272C35"
BORDER_LIGHT = "#E5E7EB"
TEXT_MUTED_DARK = "#8A92A0"
TEXT_MUTED_LIGHT = "#6B7280"
SUCCESS_GREEN = "#2E7D32"
DANGER_RED = "#D32F2F"
LOG_INK = "#9CA3AF"
TERMINAL_BG_DARK = "#0D0D0D"
TERMINAL_BG_LIGHT = "#101418"

WHITE = "#FFFFFF"
BLACK = "#000000"

FONT_FAMILY = "Outfit"
MONO_FONT = "monospace"
FONT_FILES = {"Outfit": "fonts/Outfit-Variable.ttf"}


def is_light(page: ft.Page | None = None) -> bool:
    if page is None:
        try:
            page = ft.context.page
        except Exception:
            return False
    mode = getattr(page, "theme_mode", None)
    if mode == ft.ThemeMode.LIGHT:
        return True
    if mode == ft.ThemeMode.DARK:
        return False
    return getattr(page, "platform_brightness", None) == ft.Brightness.LIGHT


def is_light_theme() -> bool:
    return is_light(None)


def bg(page: ft.Page | None = None) -> str:
    return KIRI_LIGHT_BG if is_light(page) else KIRI_DARK_BG


def surface(page: ft.Page | None = None) -> str:
    return WHITE if is_light(page) else KIRI_DARK_2


def surface_alt(page: ft.Page | None = None) -> str:
    return KIRI_LIGHT_2 if is_light(page) else SURFACE_CARD_DARK


def text(page: ft.Page | None = None) -> str:
    return "#111827" if is_light(page) else "#F3F4F6"


def text_dim(page: ft.Page | None = None) -> str:
    return TEXT_MUTED_LIGHT if is_light(page) else TEXT_MUTED_DARK


def border(page: ft.Page | None = None) -> str:
    return BORDER_LIGHT if is_light(page) else BORDER_DARK


def primary(page: ft.Page | None = None) -> str:
    return PRIMARY_DARK if is_light(page) else PRIMARY


def on_primary(page: ft.Page | None = None) -> str:
    return BLACK if not is_light(page) else WHITE


def ok(page: ft.Page | None = None) -> str:
    return SUCCESS_GREEN if is_light(page) else "#A6E3A1"


def warn(page: ft.Page | None = None) -> str:
    return DANGER_RED if is_light(page) else "#FFB4AB"


def pill_button_style() -> ft.ButtonStyle:
    return ft.ButtonStyle(
        shape=ft.RoundedRectangleBorder(radius=999),
        padding=ft.Padding(14, 0, 14, 0),
        visual_density=ft.VisualDensity.COMPACT,
        icon_size=18,
    )


def build_theme() -> tuple[ft.Theme, ft.Theme]:
    """Light and dark themes with explicit Material 3 surface roles."""

    def scheme(
        primary_c: str,
        on_primary_c: str,
        surface_c: str,
        on_surface_c: str,
        muted_c: str,
        outline_c: str,
        error_c: str,
        container_c: str,
        on_container_c: str,
    ) -> ft.ColorScheme:
        return ft.ColorScheme(
            primary=primary_c,
            on_primary=on_primary_c,
            primary_container=container_c,
            on_primary_container=on_container_c,
            secondary=primary_c,
            on_secondary=on_primary_c,
            surface=surface_c,
            on_surface=on_surface_c,
            surface_container=KIRI_LIGHT_2 if surface_c == WHITE else SURFACE_CARD_DARK,
            # on_surface_variant is the default icon/label ink in Material 3.
            # It must be readable muted text, not the border color.
            on_surface_variant=muted_c,
            error=error_c,
            on_error=WHITE,
            outline=outline_c,
        )

    light = ft.Theme(
        color_scheme_seed=PRIMARY,
        color_scheme=scheme(
            PRIMARY_DARK,
            WHITE,
            WHITE,
            "#111827",
            TEXT_MUTED_LIGHT,
            BORDER_LIGHT,
            DANGER_RED,
            PRIMARY_CONTAINER_LIGHT,
            "#003917",
        ),
        font_family=FONT_FAMILY,
        filled_button_theme=ft.FilledButtonTheme(style=pill_button_style()),
        outlined_button_theme=ft.OutlinedButtonTheme(style=pill_button_style()),
        text_button_theme=ft.TextButtonTheme(style=pill_button_style()),
    )
    dark = ft.Theme(
        color_scheme_seed=PRIMARY,
        color_scheme=scheme(
            PRIMARY,
            BLACK,
            KIRI_DARK_2,
            "#F3F4F6",
            TEXT_MUTED_DARK,
            BORDER_DARK,
            "#FFB4AB",
            PRIMARY_CONTAINER_DARK,
            "#B9FFD0",
        ),
        font_family=FONT_FAMILY,
        filled_button_theme=ft.FilledButtonTheme(style=pill_button_style()),
        outlined_button_theme=ft.OutlinedButtonTheme(style=pill_button_style()),
        text_button_theme=ft.TextButtonTheme(style=pill_button_style()),
    )
    return light, dark
