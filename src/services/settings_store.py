"""Tiny persisted settings store (JSON in the app data directory)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from core.storage_paths import data_dir

logger = logging.getLogger("Settings")


def _path() -> Path:
    return data_dir() / "settings.json"


def load() -> dict:
    try:
        return json.loads(_path().read_text(encoding="utf-8"))
    except OSError, ValueError:
        return {}


def save(values: dict) -> None:
    """Merge values into the stored settings and write them back."""
    try:
        current = load()
        current.update(values)
        _path().write_text(json.dumps(current, indent=2), encoding="utf-8")
    except OSError:
        logger.debug("settings write failed", exc_info=True)


def set_value(key: str, value) -> None:
    save({key: value})
