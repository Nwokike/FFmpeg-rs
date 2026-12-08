"""FFmpeg-style command syntax for the engine's actual surface.

The parser accepts the flags that map exactly to InputSpec/OutputSpec, and
refuses everything else with a reason. It is not a promise that every ffmpeg
flag exists in Remade 0.9.9.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

try:
    import remade_ffmpeg as rf
except Exception:  # the console still renders with the engine absent
    rf = None


class CommandError(ValueError):
    """A command this build cannot execute, with the reason."""


_NO_ARG = {
    "-y",
    "-n",
    "-hide_banner",
    "-nostdin",
    "-nostats",
    "-vn",
    "-an",
    "-sn",
    "-dn",
}

_ACCEPTED = (
    "-i, -c, -c:v, -vcodec, -c:a, -acodec, -c:s, -map, -vn, -an, -sn, -dn, "
    "-ss, -t, -to, -r, -frames:v, -s, -pix_fmt, -vf, -af, -filter_complex, "
    "-metadata, -movflags, -map_chapters, -f, -y, -n, -ar, -ac, -b:v, -b:a, "
    "-sample_fmt"
)


def tokenize(command: str) -> list[str]:
    tokens: list[str] = []
    buf: list[str] = []
    quoted = False
    quote: str | None = None
    for char in command.strip():
        if quote:
            if char == quote:
                quote = None
                quoted = True
            else:
                buf.append(char)
        elif char in "\"'":
            quote = char
        elif char.isspace():
            if buf or quoted:
                if not buf and quoted:
                    raise CommandError("empty quoted string is not a valid argument")
                tokens.append("".join(buf))
                buf = []
                quoted = False
        else:
            buf.append(char)
    if quote:
        raise CommandError(f"unterminated {quote} quote")
    if buf or quoted:
        if not buf and quoted:
            raise CommandError("empty quoted string is not a valid argument")
        tokens.append("".join(buf))
    return tokens


def _seconds(value: str, flag: str) -> float:
    try:
        if ":" in value:
            parts = [float(part) for part in value.split(":")]
            if len(parts) > 3:
                raise ValueError
            total = 0.0
            for part in parts:
                total = total * 60 + part
            result = total
        else:
            result = float(value)
    except ValueError as exc:
        raise CommandError(f"{flag} expects seconds or HH:MM:SS, got {value!r}") from exc
    if not math.isfinite(result) or result < 0:
        raise CommandError(f"{flag} expects a finite non-negative time")
    return result


def _size(value: str) -> tuple[int, int]:
    try:
        width, height = value.lower().split("x", 1)
        return int(width), int(height)
    except ValueError as exc:
        raise CommandError(f"-s expects WIDTHxHEIGHT, got {value!r}") from exc


def _rate(value: str) -> tuple[int, int]:
    try:
        rate = float(value)
    except ValueError as exc:
        raise CommandError(f"-r expects a frame rate, got {value!r}") from exc
    if rate <= 0:
        raise CommandError("-r expects a positive frame rate")
    if rate.is_integer():
        return int(rate), 1
    return round(rate * 1000), 1000


@dataclass
class CommandPlan:
    inputs: list[str]
    output: str
    format_name: str | None = None
    video_codec: str | None = None
    audio_codec: str | None = None
    subtitle_codec: str | None = None
    video_filters: str | None = None
    audio_filters: str | None = None
    filter_complex: str | None = None
    maps: list[tuple[int, str]] = field(default_factory=list)
    disabled: list[str] = field(default_factory=list)
    overwrite: bool = True
    trim_start: float | None = None
    trim_end: float | None = None
    frame_rate: tuple[int, int] | None = None
    max_video_frames: int | None = None
    audio_rate: int | None = None
    audio_channels: int | None = None
    audio_sample_format: str | None = None
    pixel_format: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    format_options: dict[str, str] = field(default_factory=dict)
    video_options: dict[str, str] = field(default_factory=dict)
    audio_options: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    remux: bool = False

    def summary(self) -> str:
        bits = [f"in={Path(self.inputs[0]).name}", f"out={Path(self.output).name}"]
        if self.remux:
            bits.append("stream-copy")
        else:
            if self.video_codec:
                bits.append(f"v={self.video_codec}")
            if self.audio_codec:
                bits.append(f"a={self.audio_codec}")
        if self.video_filters:
            bits.append(f"vf={self.video_filters}")
        if self.audio_filters:
            bits.append(f"af={self.audio_filters}")
        if self.trim_start is not None or self.trim_end is not None:
            bits.append(f"trim={self.trim_start or 0}-{self.trim_end or 'end'}")
        return " ".join(bits)

    def to_spec(self):
        if rf is None:
            raise CommandError("remade_ffmpeg is not installed")
        video = (
            rf.StreamCodec(rf.CodecId(self.video_codec), self.video_options)
            if self.video_codec and self.video_codec != "copy"
            else None
        )
        audio = (
            rf.StreamCodec(
                rf.CodecId(self.audio_codec),
                self.audio_options,
                self.audio_sample_format,
            )
            if self.audio_codec and self.audio_codec != "copy"
            else None
        )
        output = rf.OutputSpec(
            self.output,
            format=self.format_name,
            video_codec=video,
            audio_codec=audio,
            subtitle_codec=self.subtitle_codec,
            video_filters=self.video_filters,
            filter_complex=self.filter_complex,
            maps=[rf.MapSpec(index, selector) for index, selector in self.maps],
            disabled=self.disabled,
            overwrite=self.overwrite,
            max_video_frames=self.max_video_frames,
            trim_start=self.trim_start,
            trim_end=self.trim_end,
            frame_rate=self.frame_rate,
            audio_rate=self.audio_rate,
            audio_channels=self.audio_channels,
            audio_filters=self.audio_filters,
            metadata=self.metadata,
            format_options=self.format_options,
            pixel_format=self.pixel_format,
        )
        return rf.TranscodeSpec([rf.InputSpec(path) for path in self.inputs], [output])


def parse_command(command: str, *, engine=None) -> CommandPlan:
    tokens = tokenize(command)
    if tokens and tokens[0].lower() in ("ffmpeg", "ffmpeg.exe"):
        tokens = tokens[1:]
    if not tokens:
        raise CommandError(f"empty command; accepted flags: {_ACCEPTED}")
    if tokens[0] in ("-h", "-help", "--help"):
        raise CommandError(f"accepted flags: {_ACCEPTED}")

    inputs: list[str] = []
    output: str | None = None
    format_name = None
    video_codec = None
    audio_codec = None
    subtitle_codec = None
    video_filters = None
    audio_filters = None
    filter_complex = None
    maps: list[tuple[int, str]] = []
    disabled: list[str] = []
    overwrite = False
    trim_start = None
    trim_end = None
    frame_rate = None
    max_video_frames = None
    audio_rate = None
    audio_channels = None
    audio_sample_format = None
    pixel_format = None
    metadata: dict[str, str] = {}
    format_options: dict[str, str] = {}
    video_options: dict[str, str] = {}
    audio_options: dict[str, str] = {}
    notes: list[str] = []

    index = 0
    while index < len(tokens):
        current = tokens[index]
        if not current.startswith("-") or current == "-":
            if output is not None:
                raise CommandError(f"multiple outputs are not supported ({output!r}, {current!r})")
            output = current
            index += 1
            continue
        name, sep, attached = current.partition("=")
        name = name.lower()
        if name in _NO_ARG:
            if sep:
                raise CommandError(f"{name} takes no value")
            if name == "-y":
                overwrite = True
            elif name == "-n":
                overwrite = False
            elif name in ("-vn", "-an", "-sn", "-dn"):
                disabled.append(
                    {"-vn": "video", "-an": "audio", "-sn": "subtitle", "-dn": "data"}[name]
                )
            index += 1
            continue
        if sep:
            value = attached
        else:
            if index + 1 >= len(tokens):
                raise CommandError(f"{name} expects a value")
            value = tokens[index + 1]
            index += 1

        if name == "-i":
            inputs.append(value)
            index += 1
            continue
        if name == "-map":
            maps.append(_map_value(value))
            index += 1
            continue
        if name in ("-metadata", "-movflags", "-map_chapters"):
            key, equals, item = value.partition("=")
            if name == "-metadata":
                if not equals or not key:
                    raise CommandError("-metadata expects key=value")
                metadata[key] = item
            elif name == "-movflags":
                format_options["movflags"] = value
            else:
                format_options["map_chapters"] = value
            index += 1
            continue
        if name in ("-c", "-c:v", "-vcodec", "-c:a", "-acodec"):
            if name in ("-c:v", "-vcodec"):
                video_codec = value
            elif name in ("-c:a", "-acodec"):
                audio_codec = value
            else:
                if value == "copy":
                    video_codec = audio_codec = "copy"
                else:
                    video_codec = audio_codec = value
            index += 1
            continue
        if name == "-c:s":
            subtitle_codec = value
            index += 1
            continue
        if name == "-vf":
            video_filters = value
            index += 1
            continue
        if name == "-af":
            audio_filters = value
            index += 1
            continue
        if name == "-filter_complex":
            if rf is not None:
                try:
                    rf.FilterComplex(value)
                except Exception as exc:
                    raise CommandError(f"-filter_complex: {exc}") from exc
            filter_complex = value
            index += 1
            continue
        if name == "-ss":
            trim_start = _seconds(value, "-ss")
            index += 1
            continue
        if name in ("-t", "-to"):
            end = _seconds(value, name)
            trim_end = (trim_start or 0.0) + end if name == "-t" else end
            index += 1
            continue
        if name == "-r":
            frame_rate = _rate(value)
            index += 1
            continue
        if name == "-frames:v":
            try:
                max_video_frames = int(value)
            except ValueError as exc:
                raise CommandError("-frames:v expects an integer") from exc
            index += 1
            continue
        if name == "-s":
            width, height = _size(value)
            scale = f"scale={width}:{height}"
            video_filters = f"{video_filters},{scale}" if video_filters else scale
            index += 1
            continue
        if name == "-pix_fmt":
            pixel_format = value
            index += 1
            continue
        if name in ("-b:v", "-b:a"):
            (video_options if name == "-b:v" else audio_options)["b"] = value
            index += 1
            continue
        if name == "-ar":
            try:
                audio_rate = int(value)
            except ValueError as exc:
                raise CommandError("-ar expects an integer sample rate") from exc
            index += 1
            continue
        if name == "-ac":
            try:
                audio_channels = int(value)
            except ValueError as exc:
                raise CommandError("-ac expects 1 or 2 channels") from exc
            index += 1
            continue
        if name == "-sample_fmt":
            audio_sample_format = value
            index += 1
            continue
        if name == "-f":
            format_name = value
            index += 1
            continue
        raise CommandError(f"{name} is not part of the engine surface; accepted: {_ACCEPTED}")

    if not inputs:
        raise CommandError("no input: add -i <file>")
    if not output:
        raise CommandError("no output file")
    if len(inputs) > 1 and not filter_complex:
        raise CommandError(
            "multiple inputs are only supported by -filter_complex overlay in Remade 0.9.9"
        )
    if len(inputs) > 2:
        raise CommandError("-filter_complex overlay takes exactly two inputs")
    for path in inputs:
        if "://" not in path and not Path(path).is_file():
            raise CommandError(f"input not found: {path}")
    if any("://" not in path and Path(path).resolve() == Path(output).resolve() for path in inputs):
        raise CommandError("input and output are the same file")

    if rf is not None:
        for codec in (video_codec, audio_codec, subtitle_codec):
            if codec and codec != "copy":
                rf.CodecId(codec)
        if format_name and engine is not None:
            engine.format_info(format_name)
        if video_filters:
            rf.FilterChain(video_filters)
        if audio_filters:
            rf.AudioFilterChain(audio_filters)
        if filter_complex:
            rf.FilterComplex(filter_complex)

    remux = (
        video_codec == "copy"
        and audio_codec == "copy"
        and subtitle_codec in (None, "copy")
        and not video_filters
        and not audio_filters
        and not filter_complex
        and not maps
        and not disabled
        and trim_start is None
        and trim_end is None
        and max_video_frames is None
        and frame_rate is None
        and audio_rate is None
        and audio_channels is None
        and audio_sample_format is None
        and not pixel_format
        and not metadata
        and not format_options
        and len(inputs) == 1
    )
    if remux and engine is not None:
        # A pure-copy command still has to respect the container's stream
        # plan. If the engine says MP4 drops subtitles, disable them instead
        # of sending the job through RemuxJob and failing at the muxer.
        try:
            plan = engine.targets(inputs[0])
            suffix = Path(output).suffix.lstrip(".").lower()
            target = next(
                (
                    item
                    for item in plan.targets
                    if item.fidelity == "copy"
                    and (
                        item.format == format_name
                        or item.extension == suffix
                        or suffix in item.extensions
                    )
                ),
                None,
            )
            if target is not None:
                drops = []
                for stream in target.streams:
                    if getattr(stream, "action", "") == "drop":
                        media = str(getattr(stream, "media_type", ""))
                        if media and media not in drops:
                            drops.append(media)
                if drops:
                    disabled.extend(drops)
                    remux = False
                    notes.append(
                        "container drops "
                        + ", ".join(drops)
                        + "; using stream copy through transcode"
                    )
        except Exception:
            pass

    if remux:
        notes.append("stream copy with real progress and cancellation")
    elif video_codec == "copy" or audio_codec == "copy":
        notes.append("partial stream copy through transcode (no progress or cancel)")

    return CommandPlan(
        inputs=inputs,
        output=output,
        format_name=format_name,
        video_codec=video_codec,
        audio_codec=audio_codec,
        subtitle_codec=subtitle_codec,
        video_filters=video_filters,
        audio_filters=audio_filters,
        filter_complex=filter_complex,
        maps=maps,
        disabled=disabled,
        overwrite=overwrite,
        trim_start=trim_start,
        trim_end=trim_end,
        frame_rate=frame_rate,
        max_video_frames=max_video_frames,
        audio_rate=audio_rate,
        audio_channels=audio_channels,
        audio_sample_format=audio_sample_format,
        pixel_format=pixel_format,
        metadata=metadata,
        format_options=format_options,
        video_options=video_options,
        audio_options=audio_options,
        notes=notes,
        remux=remux,
    )


def _map_value(value: str) -> tuple[int, str]:
    text = value.strip()
    input_index = 0
    if ":" in text:
        head, rest = text.split(":", 1)
        if head.isdigit():
            input_index = int(head)
            text = rest
    if not text:
        return input_index, "all"
    if text.isdigit():
        return input_index, text
    head, separator, tail = text.partition(":")
    if head in ("v", "a", "s", "d", "t"):
        if separator and tail:
            raise CommandError(
                f"-map {value!r}: per-kind indices are not representable; "
                "use the stream's absolute index (e.g. -map 0:3)"
            )
        return input_index, head
    raise CommandError(f"-map expects 0, 0:v, 0:a or a stream index, got {value!r}")
