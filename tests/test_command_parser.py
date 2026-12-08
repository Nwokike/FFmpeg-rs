"""Command parser: exact mapping and honest refusals."""

from __future__ import annotations

import pytest

from services.command_parser import CommandError, parse_command, tokenize


def test_tokenizer_keeps_quoted_paths_and_refuses_empty() -> None:
    assert tokenize('ffmpeg -i "a b.mp4" out.mp4') == ["ffmpeg", "-i", "a b.mp4", "out.mp4"]
    with pytest.raises(CommandError):
        tokenize('ffmpeg -i "unterminated')


def test_parse_maps_engine_fields(tmp_path) -> None:
    source = tmp_path / "in.wav"
    source.write_bytes(b"RIFF")
    output = tmp_path / "out.flac"
    plan = parse_command(
        f'ffmpeg -i "{source}" -c:v copy -c:a flac -ss 1 -t 2 -metadata title=Hi -y "{output}"'
    )
    assert plan.inputs == [str(source)]
    assert plan.output == str(output)
    assert plan.video_codec == "copy"
    assert plan.audio_codec == "flac"
    assert plan.trim_start == 1
    assert plan.trim_end == 3
    assert plan.metadata == {"title": "Hi"}
    assert plan.overwrite is True


def test_copy_with_metadata_uses_transcode_not_remux(tmp_path) -> None:
    source = tmp_path / "in.mp4"
    source.write_bytes(b"data")
    plan = parse_command(
        f"ffmpeg -i {source} -c copy -metadata title=New -y {tmp_path / 'out.mkv'}"
    )
    assert plan.remux is False
    assert plan.metadata == {"title": "New"}


def test_audio_surface_flags_map_to_the_engine(tmp_path) -> None:
    source = tmp_path / "in.wav"
    source.write_bytes(b"RIFF")
    plan = parse_command(
        f"ffmpeg -i {source} -c:a pcm -ar 44100 -ac 1 "
        f"-sample_fmt s16 -b:a 96k -y {tmp_path / 'out.wav'}"
    )
    assert plan.audio_codec == "pcm"
    assert plan.audio_rate == 44100
    assert plan.audio_channels == 1
    assert plan.audio_sample_format == "s16"
    assert plan.audio_options == {"b": "96k"}


def test_unknown_flag_is_refused(tmp_path) -> None:
    source = tmp_path / "in.wav"
    source.write_bytes(b"RIFF")
    with pytest.raises(CommandError, match="not part of the engine surface"):
        parse_command(f"ffmpeg -i {source} -lavfi scale=1:1 out.mp4")


def test_per_kind_map_index_is_refused(tmp_path) -> None:
    source = tmp_path / "in.wav"
    source.write_bytes(b"RIFF")
    with pytest.raises(CommandError, match="per-kind indices"):
        parse_command(f"ffmpeg -i {source} -map 0:v:1 out.mp4")


def test_input_equals_output_is_refused(tmp_path) -> None:
    source = tmp_path / "in.wav"
    source.write_bytes(b"RIFF")
    with pytest.raises(CommandError, match="same file"):
        parse_command(f"ffmpeg -i {source} {source}")
