"""The app must import and render its identity without the native wheel."""

from __future__ import annotations

from core.constants import APP_NAME, ENGINE_VERSION
from services.engine_service import EngineService


def test_service_reports_a_missing_native_module_without_crashing() -> None:
    info = EngineService().info()
    assert info.expected_version == ENGINE_VERSION
    assert info.python
    if info.import_error is not None:
        assert info.version == "not loaded"
        assert info.codecs == 0
        assert info.formats == 0


def test_app_name_is_the_remade_name() -> None:
    assert APP_NAME == "Remade FFmpeg"
