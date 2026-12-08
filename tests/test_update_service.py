"""Update feed: newer-build comparison and launch URL allowlist."""

from __future__ import annotations

import json
from pathlib import Path

from core.constants import RELEASE_NOTES
from services.update_service import is_allowed_launch_url, is_newer

ROOT = Path(__file__).resolve().parent.parent


def test_newer_build_or_version_wins() -> None:
    assert is_newer(4, "2.0.0")
    assert is_newer(3, "2.2.0")
    assert not is_newer(2, "2.0.0")
    assert not is_newer("not-a-number", "2.0.0")
    assert is_newer("not-a-number", "2.1.1")


def test_only_project_hosts_are_launchable() -> None:
    assert is_allowed_launch_url("https://github.com/Nwokike/FFmpeg-rs/releases")
    assert is_allowed_launch_url(
        "https://raw.githubusercontent.com/Nwokike/FFmpeg-rs/main/version.json"
    )
    assert is_allowed_launch_url("https://play.google.com/store/apps/details?id=ng.kiri.ffmpeg")
    assert not is_allowed_launch_url("http://github.com/Nwokike/FFmpeg-rs")
    assert not is_allowed_launch_url("https://example.com/update")
    assert not is_allowed_launch_url("https://example.com\\@github.com/")
    assert not is_allowed_launch_url("")


def test_bundled_changelog_matches_the_feed() -> None:
    feed = json.loads((ROOT / "version.json").read_text(encoding="utf-8"))
    lines = tuple(
        line.removeprefix("- ").strip()
        for line in feed["release_notes"].splitlines()
        if line.strip()
    )
    assert tuple(RELEASE_NOTES) == lines
