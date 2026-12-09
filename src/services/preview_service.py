"""Media previews: images, video posters and audio facts.

Video posters use the engine itself: a one-frame transcode to a still-image
container. That keeps the app to one media engine and works on Android where a
hidden Flutter player is not available. If the engine cannot produce a poster,
the UI falls back to a styled placeholder or the video player's own frame.
"""

from __future__ import annotations

import asyncio
import logging
import threading
from dataclasses import dataclass
from pathlib import Path

from core.media import MediaSession, poster_key
from core.storage_paths import cache_dir

logger = logging.getLogger("Preview")

_POSTER_WIDTH = 480
_IMAGE_BYTES_LIMIT = 48 * 1024 * 1024


@dataclass
class PreviewData:
    kind: str
    poster: bytes | None = None
    poster_path: str | None = None
    playable: bool = False


class PreviewService:
    def __init__(self, engine) -> None:
        self.engine = engine
        self._lock = threading.Lock()

    # ── images ─────────────────────────────────────────────────────────────
    def image_bytes(self, path: str) -> bytes | None:
        try:
            p = Path(path)
            if p.stat().st_size > _IMAGE_BYTES_LIMIT:
                return None
            return p.read_bytes()
        except OSError:
            return None

    # ── video posters ──────────────────────────────────────────────────────
    def _still_pair(self):
        """Find an engine muxer/codec pair that writes a still image."""
        try:
            codecs = list(self.engine.codecs())
            formats = list(self.engine.formats())
        except Exception:
            return None, None
        preferred = ("jpeg", "mjpeg", "png", "webp", "avif")
        for wanted in preferred:
            for fmt in formats:
                if not getattr(fmt, "can_mux", False):
                    continue
                try:
                    if not fmt.mux_caps.still_image:
                        continue
                except Exception:  # noqa: S112 - capability probe
                    continue
                if wanted not in (fmt.name, *getattr(fmt, "extensions", [])):
                    continue
                for codec in codecs:
                    if not getattr(codec, "can_encode", False):
                        continue
                    if str(getattr(codec, "media_type", "")).lower().rsplit(".", 1)[-1] != "video":
                        continue
                    if codec.name.lower() in (wanted, "mjpeg" if wanted == "jpeg" else wanted):
                        try:
                            if fmt.mux_caps.accepts(codec.id):
                                return fmt, codec
                        except Exception:  # noqa: S112 - capability probe
                            continue
        return None, None

    def poster(
        self,
        path: str,
        duration_s: float | None,
        *,
        width: int = _POSTER_WIDTH,
    ) -> tuple[bytes | None, str | None]:
        try:
            import remade_ffmpeg as rf
        except Exception:
            return None, None

        fmt, codec = self._still_pair()
        if fmt is None or codec is None:
            logger.debug("no still-image muxer/codec pair; posters disabled")
            return None, None

        extension = (getattr(fmt, "extensions", None) or [fmt.name])[0].lstrip(".")
        key = poster_key(path, width)
        out = cache_dir() / "posters" / f"{key}.{extension}"
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.is_file() and out.stat().st_size > 0:
            try:
                return out.read_bytes(), str(out)
            except OSError:
                pass

        trim_start = 0.2
        if duration_s and duration_s > 1.0:
            trim_start = min(0.5, max(0.1, duration_s * 0.02))
        elif duration_s is not None:
            trim_start = 0.0

        try:
            spec = rf.OutputSpec(
                str(out),
                format=fmt.name,
                video_codec=rf.StreamCodec(rf.CodecId(codec.name), {}, None),
                video_filters=f"scale={width}:-1",
                disabled=["audio", "subtitle"],
                overwrite=True,
                max_video_frames=1,
                trim_start=trim_start,
            )
            transcode = rf.TranscodeSpec([rf.InputSpec(path)], [spec])
            with self._lock:
                self.engine.transcode(transcode)
            if out.is_file() and out.stat().st_size > 0:
                return out.read_bytes(), str(out)
        except Exception as exc:
            logger.debug("poster transcode failed for %s: %s", Path(path).name, exc)
        return None, None

    # ── session preparation ────────────────────────────────────────────────
    async def prepare(self, session: MediaSession) -> PreviewData:
        facts = session.facts
        if facts is None:
            return PreviewData(kind="unknown")
        if facts.is_image:
            data = await asyncio.to_thread(self.image_bytes, session.path)
            session.poster = data
            return PreviewData(kind="image", poster=data, playable=False)
        if facts.is_video:
            data, path = await asyncio.to_thread(self.poster, session.path, facts.duration_s)
            if data:
                session.poster = data
                session.poster_path = path
            return PreviewData(kind="video", poster=data, poster_path=path, playable=True)
        return PreviewData(kind="audio", playable=True)
