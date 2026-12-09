"""House theme: FFmpeg green, deep charcoal studio surfaces, light and dark.

Every colour choice is exposed through a semantic helper so screens never
hardcode a hex value. The palette is deliberately dark-first: the dark theme is
the design, and the light theme is a full peer rather than an inversion.
"""

from __future__ import annotations

import flet as ft

# ── Brand ───────────────────────────────────────────────────────────────────
PRIMARY = "#00C151"  # exact icon green
PRIMARY_BRIGHT = "#31E178"
PRIMARY_DARK = "#007A33"  # light-mode controls: 5.48:1 on white
PRIMARY_LIGHT = "#5BE38C"
PRIMARY_CONTAINER_DARK = "#0C3A20"
PRIMARY_CONTAINER_LIGHT = "#D9FBE6"

# ── Studio surfaces ─────────────────────────────────────────────────────────
KIRI_LIGHT_BG = "#F5F7F9"
KIRI_LIGHT_2 = "#EDF0F4"
KIRI_DARK_BG = "#0B0E12"
KIRI_DARK_2 = "#12171D"
KIRI_DARK_3 = "#181E26"
KIRI_DARK_4 = "#1F2731"

SURFACE_CARD_DARK = "#161C23"
SURFACE_CARD_LIGHT = "#FFFFFF"
BORDER_DARK = "#252D38"
BORDER_LIGHT = "#E2E6EC"
BORDER_STRONG_DARK = "#36404D"
BORDER_STRONG_LIGHT = "#CDD4DE"
TEXT_DARK = "#F3F6F9"
TEXT_LIGHT = "#101828"
TEXT_MUTED_DARK = "#96A1B0"
TEXT_MUTED_LIGHT = "#667085"
TEXT_FAINT_DARK = "#657180"
TEXT_FAINT_LIGHT = "#98A2B3"

# ── Accents ─────────────────────────────────────────────────────────────────
ACCENT_BLUE = "#4C8DFF"
ACCENT_AMBER = "#F5A524"
ACCENT_RED = "#F04438"
ACCENT_CYAN = "#22C7D6"
ACCENT_PURPLE = "#A78BFA"
ACCENT_PINK = "#F472B6"

SUCCESS_GREEN = "#2E7D32"
SUCCESS_DARK = "#6EE7A8"
DANGER_RED = "#D32F2F"
DANGER_DARK = "#FF9B95"
WARNING_DARK = "#FFC46B"
WARNING_LIGHT = "#B45309"
INFO_DARK = "#8AB4FF"
INFO_LIGHT = "#2563EB"

LOG_INK = "#9CA3AF"
TERMINAL_BG_DARK = "#080B0E"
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


# ── Semantic colours ────────────────────────────────────────────────────────
def bg(page: ft.Page | None = None) -> str:
    return KIRI_LIGHT_BG if is_light(page) else KIRI_DARK_BG


def surface(page: ft.Page | None = None) -> str:
    return SURFACE_CARD_LIGHT if is_light(page) else KIRI_DARK_2


def surface_alt(page: ft.Page | None = None) -> str:
    return KIRI_LIGHT_2 if is_light(page) else KIRI_DARK_3


def surface_raised(page: ft.Page | None = None) -> str:
    return WHITE if is_light(page) else KIRI_DARK_4


def surface_card(page: ft.Page | None = None) -> str:
    return SURFACE_CARD_LIGHT if is_light(page) else SURFACE_CARD_DARK


def border(page: ft.Page | None = None) -> str:
    return BORDER_LIGHT if is_light(page) else BORDER_DARK


def border_strong(page: ft.Page | None = None) -> str:
    return BORDER_STRONG_LIGHT if is_light(page) else BORDER_STRONG_DARK


def text(page: ft.Page | None = None) -> str:
    return TEXT_LIGHT if is_light(page) else TEXT_DARK


def text_dim(page: ft.Page | None = None) -> str:
    return TEXT_MUTED_LIGHT if is_light(page) else TEXT_MUTED_DARK


def text_faint(page: ft.Page | None = None) -> str:
    return TEXT_FAINT_LIGHT if is_light(page) else TEXT_FAINT_DARK


def primary(page: ft.Page | None = None) -> str:
    return PRIMARY_DARK if is_light(page) else PRIMARY


def primary_bright(page: ft.Page | None = None) -> str:
    return PRIMARY_DARK if is_light(page) else PRIMARY_BRIGHT


def on_primary(page: ft.Page | None = None) -> str:
    return WHITE if is_light(page) else BLACK


def primary_soft(page: ft.Page | None = None) -> str:
    return PRIMARY_CONTAINER_LIGHT if is_light(page) else PRIMARY_CONTAINER_DARK


def accent(page: ft.Page | None = None, name: str = "blue") -> str:
    table = {
        "blue": ACCENT_BLUE,
        "amber": ACCENT_AMBER,
        "red": ACCENT_RED,
        "cyan": ACCENT_CYAN,
        "purple": ACCENT_PURPLE,
        "pink": ACCENT_PINK,
        "green": primary(page),
    }
    return table.get(name, ACCENT_BLUE)


def ok(page: ft.Page | None = None) -> str:
    return SUCCESS_GREEN if is_light(page) else SUCCESS_DARK


def warn(page: ft.Page | None = None) -> str:
    return WARNING_LIGHT if is_light(page) else WARNING_DARK


def danger(page: ft.Page | None = None) -> str:
    return DANGER_RED if is_light(page) else DANGER_DARK


def info(page: ft.Page | None = None) -> str:
    return INFO_LIGHT if is_light(page) else INFO_DARK


def tint(color: str, opacity: float = 0.14) -> str:
    return ft.Colors.with_opacity(opacity, color)


# ── Decoration ──────────────────────────────────────────────────────────────
def hero_gradient(page: ft.Page | None = None) -> ft.LinearGradient:
    if is_light(page):
        return ft.LinearGradient(
            begin=ft.Alignment.TOP_LEFT,
            end=ft.Alignment.BOTTOM_RIGHT,
            colors=["#E8FBF0", "#F5F7F9", "#EEF2FF"],
        )
    return ft.LinearGradient(
        begin=ft.Alignment.TOP_LEFT,
        end=ft.Alignment.BOTTOM_RIGHT,
        colors=["#0E2A1B", "#101A20", "#0B0E12"],
    )


def card_shadow(page: ft.Page | None = None) -> list[ft.BoxShadow]:
    if is_light(page):
        return [
            ft.BoxShadow(
                blur_radius=18,
                spread_radius=0,
                color=ft.Colors.with_opacity(0.06, "#101828"),
                offset=ft.Offset(0, 6),
            )
        ]
    return [
        ft.BoxShadow(
            blur_radius=24,
            spread_radius=0,
            color=ft.Colors.with_opacity(0.30, "#000000"),
            offset=ft.Offset(0, 10),
        )
    ]


def pill_button_style() -> ft.ButtonStyle:
    return ft.ButtonStyle(
        shape=ft.RoundedRectangleBorder(radius=999),
        padding=ft.Padding(18, 0, 18, 0),
        visual_density=ft.VisualDensity.STANDARD,
        icon_size=18,
    )


def _button_theme() -> ft.ButtonStyle:
    return ft.ButtonStyle(
        shape=ft.RoundedRectangleBorder(radius=14),
        padding=ft.Padding(18, 0, 18, 0),
        visual_density=ft.VisualDensity.STANDARD,
        icon_size=18,
        elevation=0,
    )


def build_theme(font_family: str | None = None) -> tuple[ft.Theme, ft.Theme]:
    """Light and dark themes.

    Keep the Flutter Theme minimal: Flet 1.1.4's web client refuses to paint
    when given an explicit ColorScheme, a font family that is not registered,
    or custom button themes. The app's semantic colour helpers and explicit
    control styles carry the visual identity; Material supplies the seed.
    """

    light = ft.Theme(color_scheme_seed=PRIMARY)
    dark = ft.Theme(color_scheme_seed=PRIMARY)
    return light, dark
