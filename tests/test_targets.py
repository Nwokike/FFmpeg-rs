"""Engine target plans decide which streams a container can carry."""

from __future__ import annotations

from types import SimpleNamespace

from core import targets


def _stream(media: str, action: str = "copy"):
    return SimpleNamespace(media_type=media, action=action)


def test_dropped_streams_come_from_the_engine_plan() -> None:
    target = SimpleNamespace(
        streams=[
            _stream("video"),
            _stream("audio", "drop"),
            _stream("subtitle", "drop"),
            _stream("subtitle", "drop"),
        ]
    )
    assert targets.dropped_stream_types(target) == ["audio", "subtitle"]
    assert targets.dropped_stream_count(target) == 3
    assert not targets.carries_all(target)


def test_target_codecs_are_read_from_generated_args() -> None:
    target = SimpleNamespace(
        args=["-c:v", "vp9", "-c:a", "opus", "-c:s", "webvtt"],
        extension="webm",
        extensions=["webm"],
    )
    assert targets.codec_from_args(target, "video") == "vp9"
    assert targets.codec_from_args(target, "audio") == "opus"
    assert targets.codec_from_args(target, "subtitle") == "webvtt"
    assert targets.target_extension(target) == "webm"
