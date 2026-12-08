"""Brand assets loaded as bytes so Flet can tint SVGs per theme."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=8)
def load_asset_bytes(name: str) -> bytes:
    src_root = Path(__file__).resolve().parents[1]
    candidates = (
        src_root / "assets" / name,
        Path.cwd() / "assets" / name,
        Path.cwd() / "src" / "assets" / name,
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate.read_bytes()
    raise FileNotFoundError(f"App asset not found: {name}")


def app_icon_svg() -> bytes:
    return load_asset_bytes("icon.svg")
