"""Media session facts shared by every screen.

The engine probe is intentionally small: it reports the container and the
elementary streams. Duration, frame count, rotation, pixel/sample layout and
codec metadata live on the full stream objects returned by ``Engine.streams()``.
This module turns those two views into the single ``MediaSession`` the UI uses.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from pathlib import Path

_IMAGE_CODECS = {
    "jpeg",
    "mjpeg",
    "png",
    "webp",
    "gif",
    "avif",
    "jxl",
    "exr",
    "heic",
    "heif",
    "bmp",
    "tiff",
}


def _raw(value) -> str:
    """Lowercase media kind / codec name for a pyclass enum or string."""
    if value is None:
        return ""
    inner = getattr(value, "value", None)
    text = str(inner if inner is not None else value)
    return text.rsplit(".", 1)[-1].strip().lower()


def media_kind_of(stream) -> str:
    return _raw(getattr(stream, "media_type", ""))


def codec_name_of(stream) -> str:
    return _raw(getattr(stream, "codec_id", ""))


def stream_seconds(stream) -> float | None:
    duration = getattr(stream, "duration", None)
    time_base = getattr(stream, "time_base", None)
    if duration is None or time_base is None:
        return None
    try:
        seconds = float(duration) * float(time_base.as_f64())
    except TypeError, ValueError, AttributeError:
        return None
    if seconds <= 0:
        return None
    return seconds


def _safe_int(value, default: int = 0) -> int:
    try:
        return int(value)
    except TypeError, ValueError:
        return default


@dataclass(frozen=True)
class MediaFacts:
    path: str
    name: str
    size: int
    format_name: str
    kind: str  # video | audio | image | unknown
    duration_s: float | None = None
    fps: float | None = None
    bitrate: int | None = None
    width: int = 0
    height: int = 0
    rotation: float | None = None
    video_codec: str = ""
    audio_codec: str = ""
    audio_channels: int = 0
    audio_rate: int = 0
    stream_count: int = 0
    subtitle_count: int = 0
    still_image: bool = False
    has_video: bool = False
    has_audio: bool = False

    @property
    def is_video(self) -> bool:
        return self.kind == "video"

    @property
    def is_audio(self) -> bool:
        return self.kind == "audio"

    @property
    def is_image(self) -> bool:
        return self.kind == "image"

    @property
    def aspect(self) -> float | None:
        if self.width > 0 and self.height > 0:
            return self.width / self.height
        return None


@dataclass
class MediaSession:
    """One loaded source plus everything derived from it."""

    path: str
    source: str = "file"
    probe: object | None = None
    streams: list = field(default_factory=list)
    metadata: list = field(default_factory=list)
    chapters: list = field(default_factory=list)
    targets: object | None = None
    facts: MediaFacts | None = None
    poster: bytes | None = None
    poster_path: str | None = None
    loaded_at: float = field(default_factory=time.time)

    @property
    def kind(self) -> str:
        return self.facts.kind if self.facts else "unknown"

    @property
    def name(self) -> str:
        return self.facts.name if self.facts else Path(self.path).name

    @property
    def duration_s(self) -> float | None:
        return self.facts.duration_s if self.facts else None


def build_facts(
    path: str,
    probe,
    streams: list,
    *,
    size: int | None = None,
    format_info=None,
) -> MediaFacts:
    """Derive everything the UI needs from the engine's probe and streams."""
    p = Path(path)
    if size is None:
        try:
            size = p.stat().st_size
        except OSError:
            size = 0

    streams = list(streams or [])
    video = next((s for s in streams if media_kind_of(s) == "video"), None)
    audio = next((s for s in streams if media_kind_of(s) == "audio"), None)
    subtitles = [s for s in streams if media_kind_of(s) == "subtitle"]

    duration_s: float | None = None
    for stream in streams:
        seconds = stream_seconds(stream)
        if seconds is not None and (duration_s is None or seconds > duration_s):
            duration_s = seconds

    fps: float | None = None
    if video is not None and duration_s:
        frames = getattr(video, "nb_frames", None)
        if frames:
            try:
                fps = float(frames) / duration_s
            except TypeError, ValueError, ZeroDivisionError:
                fps = None

    bitrate: int | None = None
    if duration_s and size:
        bitrate = int(size * 8 / duration_s)

    still_image = False
    if format_info is not None:
        try:
            still_image = bool(format_info.mux_caps.still_image)
        except Exception:
            still_image = False

    video_codec = codec_name_of(video) if video is not None else ""
    audio_codec = codec_name_of(audio) if audio is not None else ""
    has_video = video is not None
    has_audio = audio is not None

    if still_image or (
        has_video and not has_audio and video_codec in _IMAGE_CODECS and duration_s is None
    ):
        kind = "image"
    elif has_video:
        kind = "video"
    elif has_audio:
        kind = "audio"
    else:
        kind = "unknown"

    return MediaFacts(
        path=str(p),
        name=p.name or str(p),
        size=size,
        format_name=_raw(getattr(probe, "format_name", "") or p.suffix.lstrip(".")),
        kind=kind,
        duration_s=duration_s,
        fps=fps,
        bitrate=bitrate,
        width=_safe_int(getattr(video, "width", 0)) if video else 0,
        height=_safe_int(getattr(video, "height", 0)) if video else 0,
        rotation=_safe_float(getattr(video, "rotation", None)) if video else None,
        video_codec=video_codec,
        audio_codec=audio_codec,
        audio_channels=_safe_int(getattr(audio, "channels", 0)) if audio else 0,
        audio_rate=_safe_int(getattr(audio, "sample_rate", 0)) if audio else 0,
        stream_count=len(streams),
        subtitle_count=len(subtitles),
        still_image=still_image,
        has_video=has_video,
        has_audio=has_audio,
    )


def _safe_float(value) -> float | None:
    try:
        return float(value)
    except TypeError, ValueError:
        return None


def stream_label(stream, index: int) -> str:
    """Human label for a stream card."""
    kind = media_kind_of(stream).title() or "Stream"
    codec = codec_name_of(stream).upper() or "?"
    bits = [f"{kind} {index}", codec]
    width = _safe_int(getattr(stream, "width", 0))
    height = _safe_int(getattr(stream, "height", 0))
    if width and height:
        bits.append(f"{width}x{height}")
    rate = _safe_int(getattr(stream, "sample_rate", 0))
    channels = _safe_int(getattr(stream, "channels", 0))
    if rate:
        bits.append(f"{rate / 1000:g} kHz")
    if channels:
        bits.append(f"{channels} ch")
    language = getattr(stream, "language", None)
    if language:
        bits.append(str(language))
    return " · ".join(bits)


def stream_detail_rows(stream) -> list[tuple[str, str]]:
    """Every useful exposed Stream field for the Details screen."""
    rows: list[tuple[str, str]] = []

    def add(label: str, value) -> None:
        if value is None or value == "" or value == [] or value == {}:
            return
        rows.append((label, str(value)))

    add("Type", media_kind_of(stream).title())
    add("Codec", codec_name_of(stream))
    add("Index", getattr(stream, "index", None))
    add("Time base", getattr(stream, "time_base", None))
    add("Duration", _fmt_duration(stream_seconds(stream)))
    add("Frames", getattr(stream, "nb_frames", None))
    add("Pixel format", getattr(stream, "pixel_format", None))
    add("Color range", getattr(stream, "color_range", None))
    add("Width", getattr(stream, "width", None) or None)
    add("Height", getattr(stream, "height", None) or None)
    add("Rotation", getattr(stream, "rotation", None))
    add("Sample rate", getattr(stream, "sample_rate", None) or None)
    add("Channels", getattr(stream, "channels", None) or None)
    add("Sample format", getattr(stream, "sample_format", None))
    add("Language", getattr(stream, "language", None))
    add("Name", getattr(stream, "name", None))
    add("Codec tag", getattr(stream, "codec_tag", None))
    add("Pixel aspect", getattr(stream, "pixel_aspect", None))
    add("Alpha", "yes" if getattr(stream, "alpha_mode", False) else None)
    add("Codec delay", getattr(stream, "codec_delay_ns", None) or None)
    add("Seek preroll", getattr(stream, "seek_preroll_ns", None) or None)
    disposition = getattr(stream, "disposition", None)
    if disposition is not None:
        flags = _disposition_flags(disposition)
        add("Disposition", ", ".join(flags) if flags else None)
    return rows


def _disposition_flags(disposition) -> list[str]:
    names = (
        "default",
        "dub",
        "original",
        "comment",
        "lyrics",
        "karaoke",
        "forced",
        "hearing_impaired",
        "visual_impaired",
        "clean_effects",
        "attached_pic",
        "timed_thumbnails",
        "non_diegetic",
        "captions",
        "descriptions",
        "metadata",
        "dependent",
        "still_image",
        "multilayer",
    )
    return [name.replace("_", " ") for name in names if getattr(disposition, name, None) is True]


def metadata_rows(metadata) -> list[tuple[str, str]]:
    try:
        items = metadata.items()
    except AttributeError:
        try:
            items = dict(metadata).items()
        except TypeError, ValueError:
            return []
    return [
        (str(key), str(value))
        for key, value in items
        if value is not None and str(value).strip() != ""
    ]


def chapter_rows(chapters) -> list[tuple[str, float, float]]:
    rows: list[tuple[str, float, float]] = []
    for index, chapter in enumerate(chapters or []):
        title = getattr(chapter, "title", None) or f"Chapter {index + 1}"
        try:
            start = chapter.start_in(1000) / 1000
            end = chapter.end_in(1000) / 1000
        except Exception:
            start = end = 0.0
        rows.append((str(title), float(start), float(end)))
    return rows


def poster_key(path: str, width: int = 480) -> str:
    p = Path(path)
    try:
        stat = p.stat()
        material = f"{p.resolve()}|{stat.st_mtime_ns}|{stat.st_size}|{width}"
    except OSError:
        material = f"{path}|{width}"
    return hashlib.sha256(material.encode("utf-8", "surrogatepass")).hexdigest()[:20]


def _fmt_duration(seconds: float | None) -> str | None:
    if not seconds or seconds <= 0:
        return None
    total = int(seconds)
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"
