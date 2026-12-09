"""Every screen builds with real engine data (skipped without the wheel)."""

from __future__ import annotations

import dataclasses
import struct
import wave
from pathlib import Path
from typing import ClassVar

import flet as ft
import pytest

pytest.importorskip("remade_ffmpeg")

from app_shell import build_shell
from core.media import MediaSession, build_facts
from core.state import AppState
from screens import (
    advanced,
    catalog,
    compress,
    console,
    convert,
    extract,
    filters,
    history,
    home,
    inspector,
    onboarding,
    remux,
    settings,
    targets,
    trim,
    watermark,
)
from screens.license_view import licenses_view
from services.engine_service import EngineService


class FakePage:
    theme_mode = ft.ThemeMode.DARK
    platform_brightness = ft.Brightness.DARK
    width = 420
    height = 900
    web = False
    platform = None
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


class _FakeAds:
    can_request = False

    def mobile(self) -> bool:
        return False

    def banner(self, _slot: str = "home") -> ft.Control:
        return ft.Container()

    def diagnostics(self) -> list[tuple[str, str]]:
        return [("Platform eligible", "no")]

    def mount_banner(self, _container) -> None:
        return None

    async def show_interstitial(self, **_kwargs) -> bool:
        return False


class FakeController:
    def __init__(self, page: FakePage, media: Path) -> None:
        self.page = page
        self.state = AppState(onboarding_done=True, media_path=str(media))
        self.engine = EngineService()
        self.ads = _FakeAds()
        self.shell = None
        info, metadata, chapters = self.engine.probe_with_chapters(str(media))
        streams = self.engine.streams(str(media))
        targets_plan = self.engine.targets(str(media))
        facts = build_facts(
            str(media),
            info,
            streams,
            size=media.stat().st_size,
            format_info=self.engine.format(info.format_name),
        )
        self.state.media = MediaSession(
            path=str(media),
            probe=info,
            streams=streams,
            metadata=metadata,
            chapters=chapters,
            targets=targets_plan,
            facts=facts,
        )
        self.state.probe = info
        self.state.streams = streams
        self.state.stream_metadata = metadata
        self.state.chapters = chapters
        self.state.targets = targets_plan

    def show_snack(self, _message: str, **_kwargs) -> None:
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

    def clear_finished(self) -> None:
        return None

    def request_media(self, _purpose: str = "inspector") -> None:
        return None

    def output_for(self, _stem: str, suffix: str) -> Path:
        return Path("/tmp") / f"out.{suffix}"  # noqa: S108

    def start_remux(self, *_args) -> None:
        return None

    def start_transcode(self, *_args, **_kwargs) -> None:
        return None

    def start_plan(self, *_args) -> None:
        return None

    def save_job(self, *_args) -> None:
        return None

    def share_job(self, *_args) -> None:
        return None

    async def open_job_file(self, *_args) -> None:
        return None

    def cancel_job(self, *_args) -> None:
        return None

    def open_result(self, *_args) -> None:
        return None

    def open_jobs(self) -> None:
        return None

    def launch_url(self, *_args) -> None:
        return None

    async def copy_text(self, *_args) -> None:
        return None

    def diagnostics_text(self) -> str:
        return ""

    async def report_problem(self) -> None:
        return None

    def open_notification_settings(self) -> None:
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
        "history": history.build_history,
        "inspector": inspector.build_inspector,
        "onboarding": onboarding.build_onboarding,
        "targets": targets.build_targets,
        "catalog": catalog.build_catalog,
        "convert": convert.build_convert,
        "compress": compress.build_compress,
        "extract": extract.build_extract,
        "remux": remux.build_remux,
        "trim": trim.build_trim,
        "filters": filters.build_filters,
        "watermark": watermark.build_watermark,
        "console": console.build_console,
        "settings": settings.build_settings,
        "advanced": advanced.build_advanced,
    }
    for name, builder in screens.items():
        control = builder(controller)
        assert isinstance(control, ft.Control), name
        assert not _sets_in(control), f"{name} passes a Python set to Flet"
    assert isinstance(build_shell(controller), ft.Control)
    assert isinstance(licenses_view(controller.page), ft.Control)


def _sets_in(node, _seen=None) -> list[str]:
    """Flet cannot serialize sets; walk public dataclass fields to catch one."""
    if isinstance(node, set):
        return ["set"]
    if isinstance(node, (list, tuple)):
        found: list[str] = []
        for item in node:
            found.extend(_sets_in(item, _seen))
        return found
    if isinstance(node, dict):
        found = []
        for item in node.values():
            found.extend(_sets_in(item, _seen))
        return found
    if dataclasses.is_dataclass(node):
        found = []
        for field in dataclasses.fields(node):
            if field.name.startswith("_"):
                continue
            found.extend(_sets_in(getattr(node, field.name, None), _seen))
        return found
    return []
