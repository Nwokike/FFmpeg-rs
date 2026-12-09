"""Keyboard bindings and the shortcut help data.

The page-level handler fires no matter which control holds focus. Bindings
only cover actions that actually exist in this app.
"""

from __future__ import annotations

from dataclasses import dataclass

import flet as ft

_KEY_ALIASES = {"return": "enter", "esc": "escape"}


def normalize_key(key: str) -> str:
    value = key.replace(" ", "").lower()
    return _KEY_ALIASES.get(value, value)


@dataclass(frozen=True)
class Binding:
    key: str
    ctrl: bool = False
    shift: bool = False
    alt: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "key", normalize_key(self.key))

    def matches(self, event: ft.KeyboardEvent) -> bool:
        if bool(self.ctrl) != bool(event.ctrl or event.meta):
            return False
        if self.shift != bool(event.shift):
            return False
        if self.alt != bool(event.alt):
            return False
        return normalize_key(event.key) == self.key


SHORTCUT_DOCS: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    (
        "General",
        (
            ("F1", "Open Help"),
            ("Ctrl+1", "Home"),
            ("Ctrl+2", "History"),
            ("Ctrl+3", "Settings"),
            ("Ctrl+4", "Console"),
        ),
    ),
    (
        "Console",
        (
            ("Ctrl+Enter", "Plan the command in the focused cell"),
            ("Ctrl+Shift+Enter", "Plan and run the focused cell"),
            ("Ctrl+Shift+C", "Copy the focused cell's command"),
            ("Ctrl+L", "Clear the focused cell's output"),
        ),
    ),
)
