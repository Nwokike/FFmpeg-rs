"""Light and dark palettes, resolved from the page's theme mode."""

from __future__ import annotations

import flet as ft

LIGHT_BG = "#F4F4F8"
LIGHT_SURFACE = "#FFFFFF"
LIGHT_SURFACE_ALT = "#EDEDF2"
LIGHT_TEXT = "#1E1E2E"
LIGHT_TEXT_DIM = "#5C5C6E"
LIGHT_BORDER = "#E4E4EA"
LIGHT_PRIMARY = "#1E66F5"
LIGHT_OK = "#1B7F3B"
LIGHT_WARN = "#B3261E"

DARK_BG = "#121218"
DARK_SURFACE = "#1E1E2E"
DARK_SURFACE_ALT = "#26263A"
DARK_TEXT = "#CDD6F4"
DARK_TEXT_DIM = "#A6ADC8"
DARK_BORDER = "#3E415C"
DARK_PRIMARY = "#89B4FA"
DARK_OK = "#A6E3A1"
DARK_WARN = "#F38BA8"


def is_light(page: ft.Page) -> bool:
    mode = getattr(page, "theme_mode", None)
    if mode == ft.ThemeMode.LIGHT:
        return True
    if mode == ft.ThemeMode.DARK:
        return False
    return getattr(page, "platform_brightness", None) == ft.Brightness.LIGHT


def bg(page: ft.Page) -> str:
    return LIGHT_BG if is_light(page) else DARK_BG


def surface(page: ft.Page) -> str:
    return LIGHT_SURFACE if is_light(page) else DARK_SURFACE


def surface_alt(page: ft.Page) -> str:
    return LIGHT_SURFACE_ALT if is_light(page) else DARK_SURFACE_ALT


def text(page: ft.Page) -> str:
    return LIGHT_TEXT if is_light(page) else DARK_TEXT


def text_dim(page: ft.Page) -> str:
    return LIGHT_TEXT_DIM if is_light(page) else DARK_TEXT_DIM


def border(page: ft.Page) -> str:
    return LIGHT_BORDER if is_light(page) else DARK_BORDER


def primary(page: ft.Page) -> str:
    return LIGHT_PRIMARY if is_light(page) else DARK_PRIMARY


def ok(page: ft.Page) -> str:
    return LIGHT_OK if is_light(page) else DARK_OK


def warn(page: ft.Page) -> str:
    return LIGHT_WARN if is_light(page) else DARK_WARN
