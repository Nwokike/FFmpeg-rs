"""Convert: the OutputSpec editor, driven by the engine registries."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, empty, field, section
from core import theme, tokens

try:
    import remade_ffmpeg as rf
except Exception:
    rf = None


def _pairs(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in text.split(","):
        key, sep, value = item.partition("=")
        if sep and key.strip():
            result[key.strip()] = value.strip()
    return result


def _rate(text: str):
    text = text.strip()
    if not text:
        return None
    if "/" in text:
        num, den = text.split("/", 1)
        return int(num), int(den)
    value = float(text)
    return (int(value), 1) if value.is_integer() else (round(value * 1000), 1000)


def _codec_options(controller) -> tuple[list, list, list]:
    codecs = controller.engine.codecs()
    video = [c for c in codecs if c.can_encode and str(c.media_type) == "video"]
    audio = [c for c in codecs if c.can_encode and str(c.media_type) == "audio"]
    subtitle = [c for c in codecs if str(c.media_type) == "subtitle"]
    return video, audio, subtitle


def build_convert(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    if not st.media_path or st.probe is None:
        return empty(
            page,
            "No media loaded",
            "Choose a file to configure a conversion.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN,
                on_click=lambda _e: page.run_task(controller.pick_media, "convert"),
            ),
        )
    if rf is None:
        return empty(
            page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not installed."
        )

    muxers = [fmt for fmt in controller.engine.formats() if fmt.can_mux]
    video_codecs, audio_codecs, subtitle_codecs = _codec_options(controller)
    if not muxers:
        return empty(page, "No muxer", "This engine build has no writable container.")

    default_container = st.draft.get("convert_container") or muxers[0].name
    if default_container not in {fmt.name for fmt in muxers}:
        default_container = muxers[0].name
    fmt = next(item for item in muxers if item.name == default_container)
    ext = fmt.extensions[0] if fmt.extensions else "mkv"
    values: dict[str, object] = {
        "container": default_container,
        "video": st.draft.get("convert_video", "copy"),
        "audio": st.draft.get("convert_audio", "copy"),
    }

    def remember(key: str, value: object) -> None:
        values[key] = value
        st.draft[f"convert_{key}"] = value

    container = ft.Dropdown(
        label="Container",
        value=default_container,
        options=[
            ft.DropdownOption(key=item.name, text=f"{item.name} ({', '.join(item.extensions)})")
            for item in muxers
        ],
        on_select=lambda e: remember("container", e.control.value),
    )
    video = ft.Dropdown(
        label="Video",
        value=values["video"],
        options=[ft.DropdownOption(key="copy", text="copy (stream copy)")]
        + [ft.DropdownOption(key=item.name, text=item.name) for item in video_codecs],
        on_select=lambda e: remember("video", e.control.value),
    )
    audio = ft.Dropdown(
        label="Audio",
        value=values["audio"],
        options=[ft.DropdownOption(key="copy", text="copy (stream copy)")]
        + [ft.DropdownOption(key=item.name, text=item.name) for item in audio_codecs],
        on_select=lambda e: remember("audio", e.control.value),
    )
    subtitle = ft.Dropdown(
        label="Subtitle",
        value="none",
        options=[ft.DropdownOption(key="none", text="unchanged")]
        + [ft.DropdownOption(key=item.name, text=item.name) for item in subtitle_codecs],
        on_select=lambda e: values.__setitem__("subtitle", e.control.value or None),
    )
    video_filters = field(page, "Video filters (-vf)", hint="scale=1280:720,crop=...")
    audio_filters = field(page, "Audio filters (-af)", hint="volume=-6dB,aresample=48000")
    complex_filter = field(page, "Filter complex (-filter_complex)", hint="overlay=10:10")
    trim_start = field(page, "Trim start (seconds)")
    trim_end = field(page, "Trim end (seconds)")
    frame_rate = field(page, "Frame rate", hint="24, 29.97 or 30000/1001")
    max_frames = field(page, "Max video frames")
    audio_rate = field(page, "Audio rate", hint="48000")
    audio_channels = field(page, "Audio channels", hint="1 or 2")
    pixel_format = field(page, "Pixel format", hint="yuv420p")
    maps = field(page, "Maps", hint="0:v,0:a")
    disabled = field(page, "Disabled streams", hint="video,audio,subtitle")
    metadata = field(page, "Metadata", hint="title=My video,artist=...")
    format_options = field(page, "Format options", hint="movflags=+faststart,hls_time=6")
    video_options = field(page, "Video codec options", hint="crf=23,preset=medium")
    audio_options = field(page, "Audio codec options", hint="b=128k")
    status = ft.Text("", size=tokens.FONT_SM, color=theme.text_dim(page))

    def run(_e=None) -> None:
        if rf is None:
            return
        try:
            chosen = next(item for item in muxers if item.name == container.value)
            output_ext = chosen.extensions[0] if chosen.extensions else "mkv"
            output = controller.output_for(f"{Path(st.media_path).stem}-converted", output_ext)
            video_name = video.value or None
            audio_name = audio.value or None
            video_spec = (
                rf.StreamCodec(rf.CodecId(video_name), _pairs(video_options.value))
                if video_name and video_name != "copy"
                else None
            )
            audio_spec = (
                rf.StreamCodec(rf.CodecId(audio_name), _pairs(audio_options.value))
                if audio_name and audio_name != "copy"
                else None
            )
            map_specs = []
            for item in (maps.value or "").split(","):
                item = item.strip()
                if not item:
                    continue
                input_index = 0
                selector = item
                if ":" in item:
                    head, tail = item.split(":", 1)
                    if head.isdigit():
                        input_index, selector = int(head), tail
                map_specs.append(rf.MapSpec(input_index, selector))
            output_spec = rf.OutputSpec(
                str(output),
                format=chosen.name,
                video_codec=video_spec,
                audio_codec=audio_spec,
                subtitle_codec=subtitle.value
                if subtitle.value and subtitle.value != "none"
                else None,
                video_filters=video_filters.value or None,
                filter_complex=complex_filter.value or None,
                maps=map_specs,
                disabled=[
                    item.strip() for item in (disabled.value or "").split(",") if item.strip()
                ],
                overwrite=True,
                max_video_frames=int(max_frames.value) if max_frames.value.strip() else None,
                trim_start=float(trim_start.value) if trim_start.value.strip() else None,
                trim_end=float(trim_end.value) if trim_end.value.strip() else None,
                frame_rate=_rate(frame_rate.value),
                audio_rate=int(audio_rate.value) if audio_rate.value.strip() else None,
                audio_channels=int(audio_channels.value) if audio_channels.value.strip() else None,
                audio_filters=audio_filters.value or None,
                metadata=_pairs(metadata.value),
                format_options=_pairs(format_options.value),
                pixel_format=pixel_format.value or None,
            )
            if (
                video_name in (None, "copy")
                and audio_name in (None, "copy")
                and not video_filters.value
                and not audio_filters.value
                and not complex_filter.value
                and not map_specs
                and not disabled.value
                and not trim_start.value
                and not trim_end.value
            ):
                controller.start_remux(st.media_path, str(output), chosen.name)
            else:
                controller.start_transcode(
                    rf.TranscodeSpec([rf.InputSpec(st.media_path)], [output_spec]),
                    st.media_path,
                    str(output),
                )
            status.value = f"Queued {output.name}"
            status.color = theme.ok(page)
            page.update()
        except Exception as exc:
            status.value = str(exc)
            status.color = theme.warn(page)
            page.update()

    controls = [
        ft.Text(
            Path(st.media_path).name,
            size=tokens.FONT_LG,
            weight=ft.FontWeight.BOLD,
            color=theme.text(page),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    section(page, "Output"),
                    container,
                    ft.Row(controls=[video, audio], spacing=tokens.SPACE_SM, wrap=True),
                    subtitle,
                    ft.Text(
                        f"Writes .{ext} · engine chooses what the codecs and container can carry",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    section(page, "Filters and timing"),
                    video_filters,
                    audio_filters,
                    complex_filter,
                    ft.Row(
                        controls=[trim_start, trim_end, frame_rate],
                        spacing=tokens.SPACE_SM,
                        wrap=True,
                    ),
                    ft.Row(
                        controls=[max_frames, audio_rate, audio_channels],
                        spacing=tokens.SPACE_SM,
                        wrap=True,
                    ),
                    pixel_format,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    section(page, "Streams and options"),
                    maps,
                    disabled,
                    metadata,
                    format_options,
                    video_options,
                    audio_options,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        ft.FilledButton(
            "Run conversion",
            icon=ft.Icons.PLAY_ARROW_ROUNDED,
            height=tokens.CONTROL_LG,
            on_click=run,
        ),
        status,
    ]
    return ft.Column(
        controls=controls,
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
