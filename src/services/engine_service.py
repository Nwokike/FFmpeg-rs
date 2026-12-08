"""Engine service: the PyO3 module is the engine.

No CLI, no subprocess. The module is imported once and every call goes straight
into Rust.
"""

from __future__ import annotations

import asyncio
import platform
import traceback
from dataclasses import dataclass

from core.constants import ENGINE_DISTRIBUTION, ENGINE_VERSION, cache_directory

try:
    import remade_ffmpeg
except Exception:  # pragma: no cover - the verification screen shows this
    remade_ffmpeg = None
    _IMPORT_ERROR = traceback.format_exc()
else:
    _IMPORT_ERROR = None


@dataclass(frozen=True)
class EngineInfo:
    version: str
    codecs: int
    formats: int
    module_file: str
    python: str
    machine: str
    import_error: str | None
    distribution: str
    expected_version: str


class EngineService:
    def __init__(self) -> None:
        self.engine = remade_ffmpeg.Engine() if remade_ffmpeg is not None else None

    def info(self) -> EngineInfo:
        if remade_ffmpeg is None or self.engine is None:
            return EngineInfo(
                version="not loaded",
                codecs=0,
                formats=0,
                module_file="not loaded",
                python=platform.python_version(),
                machine=platform.machine(),
                import_error=_IMPORT_ERROR,
                distribution=ENGINE_DISTRIBUTION,
                expected_version=ENGINE_VERSION,
            )
        return EngineInfo(
            version=getattr(remade_ffmpeg, "RFF_VERSION", "unknown"),
            codecs=len(self.engine.codecs()),
            formats=len(self.engine.formats()),
            module_file=getattr(remade_ffmpeg, "__file__", "unknown"),
            python=platform.python_version(),
            machine=platform.machine(),
            import_error=None,
            distribution=ENGINE_DISTRIBUTION,
            expected_version=ENGINE_VERSION,
        )

    async def run_self_test(self):
        if self.engine is None:
            raise RuntimeError("the remade_ffmpeg module is not loaded")
        return await asyncio.to_thread(
            self.engine.self_test,
            cache_directory(),
        )
