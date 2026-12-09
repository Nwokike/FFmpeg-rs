"""Writable app directories shared by desktop and Android.

Two tiers matter:
- ``data_dir()/outputs`` holds finished user results. It survives a cache clear
  and is what History points at.
- ``cache_dir()`` holds only regenerable bytes: picked copies, captures,
  posters and temporary engine scratch.
"""

from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path


def _env_dir(key: str, fallback: Path) -> Path:
    value = os.environ.get(key)
    path = Path(value) if value else fallback
    path.mkdir(parents=True, exist_ok=True)
    return path


def cache_dir() -> Path:
    return _env_dir(
        "FLET_APP_STORAGE_CACHE",
        Path(tempfile.gettempdir()) / "remade-ffmpeg-cache",
    )


def data_dir() -> Path:
    return _env_dir(
        "FLET_APP_STORAGE_DATA",
        Path.home() / ".local" / "share" / "ng.kiri.ffmpeg",
    )


def temp_dir() -> Path:
    return _env_dir(
        "FLET_APP_STORAGE_TEMP",
        Path(tempfile.gettempdir()) / "remade-ffmpeg-temp",
    )


def outputs_dir() -> Path:
    path = data_dir() / "outputs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def posters_dir() -> Path:
    path = cache_dir() / "posters"
    path.mkdir(parents=True, exist_ok=True)
    return path


def captures_dir() -> Path:
    path = cache_dir() / "captures"
    path.mkdir(parents=True, exist_ok=True)
    return path


def picked_dir() -> Path:
    path = cache_dir() / "picked"
    path.mkdir(parents=True, exist_ok=True)
    return path


def output_path(name: str) -> Path:
    path = outputs_dir() / name
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def unique_output(stem: str, suffix: str) -> Path:
    if not suffix.startswith("."):
        suffix = f".{suffix}"
    candidate = output_path(f"{stem}{suffix}")
    if not candidate.exists():
        return candidate
    for index in range(2, 10_000):
        candidate = output_path(f"{stem} ({index}){suffix}")
        if not candidate.exists():
            return candidate
    raise RuntimeError("could not allocate an output file name")


def cache_bytes(name: str, data: bytes) -> Path:
    original = Path(name)
    digest = hashlib.sha256(data).hexdigest()[:10]
    path = picked_dir() / f"{original.stem}-{digest}{original.suffix or '.bin'}"
    path.write_bytes(data)
    return path


def human_size(path: Path | None) -> int:
    if path is None:
        return 0
    try:
        if path.is_file():
            return path.stat().st_size
        if path.is_dir():
            return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
    except OSError:
        return 0
    return 0
