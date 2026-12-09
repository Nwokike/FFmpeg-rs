"""Console focus changes must not let a stale blur clear the active editor."""

from __future__ import annotations

from app_controller import AppController
from core.state import AppState, ConsoleCell


def test_stale_blur_is_ignored() -> None:
    controller = AppController.__new__(AppController)
    controller.state = AppState(
        console_cells=[ConsoleCell(id="a"), ConsoleCell(id="b")],
        console_active_id="a",
    )
    controller._console_editing_id = None
    controller._save_console_sources = lambda: None

    AppController.set_console_editing(controller, "a", True)
    AppController.set_console_editing(controller, "b", True)
    assert controller.state.console_editing is True
    assert controller._console_editing_id == "b"

    # The old cell's blur arrives after the user moved to another cell.
    AppController.set_console_editing(controller, "a", False)
    assert controller.state.console_editing is True
    assert controller._console_editing_id == "b"

    AppController.set_console_editing(controller, "b", False)
    assert controller.state.console_editing is False
    assert controller._console_editing_id is None
