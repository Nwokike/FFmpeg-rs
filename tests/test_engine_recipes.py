"""The exact OutputSpec recipes the screens use must run on engine 0.9.9."""

from __future__ import annotations

import struct
import wave
from pathlib import Path

import pytest

pytest.importorskip("remade_ffmpeg")

import remade_ffmpeg as rf

from services.preview_service import PreviewService


def _y4m(path: Path, width: int = 64, height: int = 64, frames: int = 8) -> None:
    with path.open("wb") as handle:
        handle.write(f"YUV4MPEG2 W{width} H{height} F10:1 Ip A1:1 C420jpeg\n".encode())
        y = bytes([128]) * (width * height)
        c = bytes([128]) * (width * height // 4)
        for _ in range(frames):
            handle.write(b"FRAME\n")
            handle.write(y)
            handle.write(c)
            handle.write(c)


def _video(tmp_path: Path) -> Path:
    source = tmp_path / "source.y4m"
    _y4m(source)
    target = tmp_path / "source.mp4"
    rf.Engine().transcode(
        rf.TranscodeSpec(
            [rf.InputSpec(str(source))],
            [
                rf.OutputSpec(
                    str(target),
                    format="mp4",
                    video_codec=rf.StreamCodec(rf.CodecId("h264"), {"crf": "30", "preset": "fast"}),
                    frame_rate=(10, 1),
                    overwrite=True,
                )
            ],
        )
    )
    return target


def test_engine_accepts_every_output_recipe(tmp_path: Path) -> None:
    engine = rf.Engine()
    source = _video(tmp_path)

    recipes = {
        "compress.mp4": rf.OutputSpec(
            str(tmp_path / "compress.mp4"),
            format="mp4",
            video_codec=rf.StreamCodec(rf.CodecId("h264"), {"b": "120k"}),
            disabled=["subtitle"],
            overwrite=True,
        ),
        "frame.jpg": rf.OutputSpec(
            str(tmp_path / "frame.jpg"),
            format="jpeg",
            video_codec=rf.StreamCodec(rf.CodecId("jpeg"), {}),
            disabled=["audio", "subtitle"],
            max_video_frames=1,
            trim_start=0.2,
            overwrite=True,
        ),
        "clip.gif": rf.OutputSpec(
            str(tmp_path / "clip.gif"),
            format="gif",
            video_codec=rf.StreamCodec(rf.CodecId("gif"), {}),
            disabled=["audio", "subtitle"],
            frame_rate=(5, 1),
            video_filters="scale=32:-1",
            overwrite=True,
        ),
        "filters.mp4": rf.OutputSpec(
            str(tmp_path / "filters.mp4"),
            format="mp4",
            video_codec=rf.StreamCodec(rf.CodecId("h264"), {"preset": "fast"}),
            video_filters="hflip,scale=-1:32",
            overwrite=True,
        ),
        "watermark.mp4": rf.OutputSpec(
            str(tmp_path / "watermark.mp4"),
            format="mp4",
            video_codec=rf.StreamCodec(rf.CodecId("h264"), {"preset": "fast"}),
            filter_complex="overlay=2:2",
            disabled=["subtitle"],
            overwrite=True,
        ),
    }
    for name, spec in recipes.items():
        inputs = [rf.InputSpec(str(source))]
        if name == "watermark.mp4":
            inputs.append(rf.InputSpec(str(Path("src/assets/icon.png"))))
        engine.transcode(rf.TranscodeSpec(inputs, [spec]))
        assert (tmp_path / name).is_file(), name

    remuxed = tmp_path / "remux.mkv"
    rf.RemuxJob(engine, str(source), str(remuxed), "matroska", True).run()
    assert remuxed.is_file()

    poster, poster_path = PreviewService(engine).poster(str(source), 0.8)
    assert poster and poster_path


def test_audio_extraction_recipes(tmp_path: Path) -> None:
    engine = rf.Engine()
    source = tmp_path / "tone.wav"
    with wave.open(str(source), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(8000)
        handle.writeframes(b"".join(struct.pack("<h", 1000) for _ in range(800)))

    engine.transcode(
        rf.TranscodeSpec(
            [rf.InputSpec(str(source))],
            [
                rf.OutputSpec(
                    str(tmp_path / "tone.mp3"),
                    format="mp3",
                    audio_codec=rf.StreamCodec(rf.CodecId("mp3"), {"b": "128k"}),
                    disabled=["video", "subtitle"],
                    overwrite=True,
                )
            ],
        )
    )
    assert (tmp_path / "tone.mp3").is_file()
