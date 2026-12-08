"""Flet entry point."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import flet as ft

from app_shell import build_shell
from core import theme
from core.constants import APP_NAME
from services.engine_service import EngineService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)


def main(page: ft.Page) -> None:
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.bgcolor = theme.bg(page)
    page.padding = 0
    page.spacing = 0

    try:
        page.window.width = 440
        page.window.height = 900
        page.window.min_width = 340
        page.window.min_height = 600
    except Exception:
        pass

    service = EngineService()

    def rebuild(_event=None) -> None:
        page.bgcolor = theme.bg(page)
        page.controls.clear()
        page.add(build_shell(page, service))
        page.update()

    page.on_platform_brightness_change = lambda _e: rebuild()
    rebuild()


if __name__ == "__main__":
    assets = Path(__file__).resolve().parent / "assets"
    ft.run(main, assets_dir=str(assets) if assets.is_dir() else None)
