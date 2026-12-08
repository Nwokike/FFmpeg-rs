"""The PyO3 engine is the only engine.

Every list comes from the engine registries. Nothing here names a codec,
container, filter or target.
"""

from __future__ import annotations

import asyncio
import platform
import traceback
from dataclasses import dataclass

from core.constants import (
    ENGINE_DISTRIBUTION,
    ENGINE_VERSION,
    self_test_directory,
)

try:
    import remade_ffmpeg
except Exception:  # pragma: no cover - shown by the UI when the wheel is absent
    remade_ffmpeg = None
    _IMPORT_ERROR = traceback.format_exc()
else:
    _IMPORT_ERROR = None


class EngineUnavailable(RuntimeError):
    pass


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
        self.import_error = _IMPORT_ERROR

    def require(self):
        if remade_ffmpeg is None or self.engine is None:
            raise EngineUnavailable(self.import_error or "remade_ffmpeg is not installed")
        return self.engine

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

    # ── registries ────────────────────────────────────────────────────────
    def codecs(self):
        return self.require().codecs()

    def formats(self):
        return self.require().formats()

    def matrix(self):
        return self.require().format_matrix()

    def readable_extensions(self):
        return self.require().readable_extensions()

    def codec(self, name: str):
        return self.require().codec_info(name)

    def format(self, name: str):
        return self.require().format_info(name)

    def can_convert(self, source: str, target: str) -> bool:
        if remade_ffmpeg is None:
            raise EngineUnavailable(_IMPORT_ERROR or "remade_ffmpeg is not installed")
        return self.require().can_convert(
            remade_ffmpeg.PixelFormat.from_name(source),
            remade_ffmpeg.PixelFormat.from_name(target),
        )

    # ── probe ─────────────────────────────────────────────────────────────
    def probe(self, path: str):
        return self.require().probe(path)

    def probe_with_chapters(self, path: str):
        return self.require().probe_with_chapters(path)

    def streams(self, path: str):
        return self.require().streams(path)

    def targets(self, path: str):
        return self.require().targets(path)

    def targets_for_streams(self, streams):
        if remade_ffmpeg is None:
            raise EngineUnavailable(_IMPORT_ERROR or "remade_ffmpeg is not installed")
        sources = [
            remade_ffmpeg.SourceStream(
                stream.index,
                remade_ffmpeg.MediaType(str(stream.media_type)),
                remade_ffmpeg.CodecId(str(stream.codec_id)),
            )
            for stream in streams
        ]
        return self.require().targets_for_streams(sources)

    # ── run ───────────────────────────────────────────────────────────────
    def transcode(self, spec):
        return self.require().transcode(spec)

    def remux_job(self, input_path: str, output_path: str, format_name=None, overwrite=False):
        return remade_ffmpeg.RemuxJob(
            self.require(),
            input_path,
            output_path,
            format_name,
            overwrite,
        )

    def filter_validate(self, video: str | None, audio: str | None) -> None:
        if remade_ffmpeg is None:
            raise EngineUnavailable(_IMPORT_ERROR or "remade_ffmpeg is not installed")
        if video:
            remade_ffmpeg.FilterChain(video)
        if audio:
            remade_ffmpeg.AudioFilterChain(audio)

    def self_test(self):
        return self.require().self_test(self_test_directory())

    # ── async wrappers for Flet ───────────────────────────────────────────
    async def async_probe(self, path: str):
        return await asyncio.to_thread(self.probe_with_chapters, path)

    async def async_streams(self, path: str):
        return await asyncio.to_thread(self.streams, path)

    async def async_targets(self, path: str):
        return await asyncio.to_thread(self.targets, path)

    async def async_self_test(self):
        return await asyncio.to_thread(self.self_test)

    async def run_self_test(self):
        return await self.async_self_test()
