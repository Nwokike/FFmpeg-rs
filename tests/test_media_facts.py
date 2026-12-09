"""Media facts derived from the engine's full stream view."""

from __future__ import annotations

from types import SimpleNamespace

from core.media import build_facts, stream_seconds


def _rational(num: int, den: int):
    return SimpleNamespace(as_f64=lambda: num / den)


def _stream(kind: str, **overrides):
    base = {
        "media_type": kind,
        "codec_id": {"video": "h264", "audio": "aac", "subtitle": "subrip"}.get(kind, kind),
        "time_base": _rational(1, 1000),
        "duration": 12_000,
        "nb_frames": 300,
        "width": 1920,
        "height": 1080,
        "sample_rate": 48_000,
        "channels": 2,
        "rotation": 0.0,
    }
    base.update(overrides)
    return SimpleNamespace(**base)


def test_video_facts_use_stream_duration_and_frame_count() -> None:
    probe = SimpleNamespace(format_name="mp4")
    facts = build_facts(
        "/tmp/movie.mp4",  # noqa: S108
        probe,
        [_stream("video"), _stream("audio")],
        size=12_000_000,
    )
    assert facts.kind == "video"
    assert facts.duration_s == 12.0
    assert facts.fps == 25.0
    assert facts.bitrate == 8_000_000
    assert facts.width == 1920
    assert facts.has_video and facts.has_audio


def test_audio_only_is_audio() -> None:
    facts = build_facts(
        "/tmp/voice.wav",  # noqa: S108
        SimpleNamespace(format_name="wav"),
        [_stream("audio", duration=4_000)],
        size=384_000,
    )
    assert facts.kind == "audio"
    assert facts.duration_s == 4.0
    assert not facts.has_video


def test_still_image_capability_wins() -> None:
    format_info = SimpleNamespace(mux_caps=SimpleNamespace(still_image=True))
    facts = build_facts(
        "/tmp/picture.png",  # noqa: S108
        SimpleNamespace(format_name="png"),
        [_stream("video", codec_id="png", duration=None, nb_frames=None)],
        size=1000,
        format_info=format_info,
    )
    assert facts.kind == "image"
    assert facts.duration_s is None


def test_stream_seconds_handles_missing_timing() -> None:
    assert stream_seconds(_stream("video")) == 12.0
    assert stream_seconds(SimpleNamespace(duration=None, time_base=None)) is None
    assert stream_seconds(SimpleNamespace(duration=0, time_base=_rational(1, 1000))) is None
