"""Keyboard bindings match the shipped information architecture."""

from __future__ import annotations

from types import SimpleNamespace

from core.shortcuts import SHORTCUT_DOCS, Binding


def _event(key: str, *, ctrl: bool = False, shift: bool = False, alt: bool = False):
    return SimpleNamespace(key=key, ctrl=ctrl, meta=False, shift=shift, alt=alt)


def test_general_shortcuts_point_at_the_three_tabs_and_console() -> None:
    general = dict(SHORTCUT_DOCS[0][1])
    assert general["Ctrl+1"] == "Home"
    assert general["Ctrl+2"] == "History"
    assert general["Ctrl+3"] == "Settings"
    assert general["Ctrl+4"] == "Console"


def test_binding_matches_modifiers_and_normalizes_keys() -> None:
    assert Binding("Enter", ctrl=True).matches(_event("enter", ctrl=True))
    assert not Binding("Enter", ctrl=True).matches(_event("enter"))
    assert Binding("F1").matches(_event("f1"))
    assert not Binding("1", ctrl=True).matches(_event("1", ctrl=True, shift=True))
