"""Every screen builds with real engine data (skipped without the wheel)."""

from __future__ import annotations

import struct
import wave
from pathlib import Path
from typing import ClassVar

import flet as ft
import pytest

pytest.importorskip("remade_ffmpeg")

from app_shell import build_shell
from core.state import AppState
from screens import (
    catalog,
    console,
    convert,
    filters,
    home,
    inspector,
    queue,
    remux,
    settings,
    targets,
    trim,
)
from screens.license_view import licenses_view
from services.engine_service import EngineService


class FakePage:
    theme_mode = ft.ThemeMode.DARK
    platform_brightness = ft.Brightness.DARK
    width = 420
    height = 900
    controls: ClassVar[list] = []
    overlay: ClassVar[list] = []
    services: ClassVar[list] = []
    fonts: ClassVar[dict] = {}

    def run_task(self, *_args, **_kwargs) -> None:
        return None

    def update(self) -> None:
        return None

    def add(self, *_args, **_kwargs) -> None:
        return None

    def show_dialog(self, *_args, **_kwargs) -> None:
        return None

    def pop_dialog(self) -> None:
        return None


class _NoAds:
    def banner(self, _slot: str = "home") -> ft.Control:
        return ft.Container()


class FakeController:
    def __init__(self, page: FakePage, media: Path) -> None:
        self.page = page
        self.state = AppState(onboarding_done=True, media_path=str(media))
        self.engine = EngineService()
        self.ads = _NoAds()
        info, _metadata, chapters = self.engine.probe_with_chapters(str(media))
        self.state.probe = info
        self.state.chapters = chapters
        self.state.streams = self.engine.streams(str(media))
        self.state.targets = self.engine.targets(str(media))

    def show_snack(self, _message: str) -> None:
        return None

    def navigate(self, view: str) -> None:
        self.state.active_view = view

    def select_tab(self, index: int) -> None:
        self.state.active_tab = index

    def back(self) -> None:
        return None

    def cycle_theme(self) -> None:
        return None

    def set_theme_mode(self, _mode: str) -> None:
        return None

    def open_help(self) -> None:
        return None

    def open_update_dialog(self) -> None:
        return None

    def clear_cache(self) -> None:
        return None

    def output_for(self, _stem: str, suffix: str) -> Path:
        return Path("/tmp") / f"out.{suffix}"  # noqa: S108

    def start_remux(self, *_args) -> None:
        return None

    def start_transcode(self, *_args) -> None:
        return None

    def start_plan(self, *_args) -> None:
        return None

    def save_job(self, *_args) -> None:
        return None

    def share_job(self, *_args) -> None:
        return None

    def cancel_job(self, *_args) -> None:
        return None


def test_every_screen_builds(tmp_path: Path) -> None:
    media = tmp_path / "tone.wav"
    with wave.open(str(media), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(8000)
        handle.writeframes(b"".join(struct.pack("<h", 1000) for _ in range(800)))

    controller = FakeController(FakePage(), media)
    screens = {
        "home": home.build_home,
        "inspector": inspector.build_inspector,
        "targets": targets.build_targets,
        "catalog": catalog.build_catalog,
        "convert": convert.build_convert,
        "remux": remux.build_remux,
        "trim": trim.build_trim,
        "filters": filters.build_filters,
        "console": console.build_console,
        "queue": queue.build_queue,
        "settings": settings.build_settings,
    }
    for name, builder in screens.items():
        control = builder(controller)
        assert isinstance(control, ft.Control), name
    assert isinstance(build_shell(controller), ft.Control)
    assert isinstance(licenses_view(controller.page), ft.Control)
