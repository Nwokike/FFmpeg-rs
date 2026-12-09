"""Flet entry point."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import flet as ft

from app_controller import AppController
from core import theme
from core.constants import APP_NAME

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)


def main(page: ft.Page) -> None:
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.SYSTEM
    light_theme, dark_theme = theme.build_theme()
    page.theme = light_theme
    if not getattr(page, "web", False):
        page.dark_theme = dark_theme
    page.bgcolor = theme.bg(page)
    if not getattr(page, "web", False):
        page.padding = 0
        page.spacing = 0
        try:
            page.window.width = 460
            page.window.height = 920
            page.window.min_width = 360
            page.window.min_height = 640
        except Exception:
            pass

    controller = AppController(page)
    page.on_platform_brightness_change = lambda _e: (
        controller.shell.rebuild() if controller.shell else None
    )
    page.on_resize = lambda _e: controller.render(light=True)
    page.on_app_lifecycle_state_change = lambda e: page.run_task(controller.on_lifecycle, e)
    page.on_view_pop = lambda _e: controller.handle_system_back()
    page.on_keyboard_event = controller.handle_keyboard_event
    page.on_error = lambda event: logging.getLogger("UI").error(
        "Unhandled UI error: %s", getattr(event, "data", event)
    )
    # The controller mounts the stable shell during construction. Backgrounding
    # must NOT cancel the job: the foreground service keeps the process alive
    # and the notification carries progress/cancel.
    controller.render(light=True)


if __name__ == "__main__":
    assets = Path(__file__).resolve().parent / "assets"
    ft.run(main, assets_dir=str(assets) if assets.is_dir() else None)
