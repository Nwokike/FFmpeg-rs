"""Persisted console command history."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from core.storage_paths import data_dir

logger = logging.getLogger("ConsoleHistory")
_MAX = 50


def _path() -> Path:
    return data_dir() / "console_history.json"


def load() -> list[str]:
    try:
        rows = json.loads(_path().read_text(encoding="utf-8"))
    except OSError, ValueError:
        return []
    if not isinstance(rows, list):
        return []
    return [row for row in rows if isinstance(row, str) and row.strip()][-_MAX:]


def save(commands: list[str]) -> None:
    cleaned: list[str] = []
    for command in commands:
        text = command.strip()
        if text and (not cleaned or cleaned[-1] != text):
            cleaned.append(text)
    try:
        _path().write_text(
            json.dumps(cleaned[-_MAX:], indent=2),
            encoding="utf-8",
        )
    except OSError:
        logger.debug("console history write failed", exc_info=True)
