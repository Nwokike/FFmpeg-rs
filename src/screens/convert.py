"""Convert: the OutputSpec editor, driven by the engine registries."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, empty, field, section
from core import targets as target_helpers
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

    targets = target_helpers.target_list(controller)
    video_codecs, audio_codecs, _subtitle_codecs = _codec_options(controller)
    if not targets:
        return empty(
            page,
            "No output target",
            "The engine did not report a writable target for this file.",
        )

    default = target_helpers.default_target(controller, targets)
    default_index = targets.index(default) if default in targets else 0
    stored_index = st.draft.get("convert_target_index")
    try:
        current_index = int(stored_index)
    except TypeError, ValueError:
        current_index = default_index
    if not 0 <= current_index < len(targets):
        current_index = default_index
    current_target = targets[current_index]
    selected = {"index": current_index}

    video_names = {"copy"} | {item.name for item in video_codecs}
    audio_names = {"copy"} | {item.name for item in audio_codecs}

    def _initial_codec(media: str, allowed: set[str]) -> str:
        stored = st.draft.get(f"convert_{media}")
        if stored in allowed:
            return stored
        from_target = target_helpers.codec_from_args(current_target, media)
        return from_target if from_target in allowed else "copy"

    values: dict[str, object] = {
        "video": _initial_codec("video", video_names),
        "audio": _initial_codec("audio", audio_names),
        "subtitle": target_helpers.codec_from_args(current_target, "subtitle"),
    }

    def remember(key: str, value: object) -> None:
        values[key] = value
        st.draft[f"convert_{key}"] = value

    writes = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))
    target_notes = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    def target_subtitle(target):
        codec = target_helpers.codec_from_args(target, "subtitle")
        return None if codec in (None, "copy") else codec

    def update_target_text() -> None:
        target = targets[selected["index"]]
        extension = target_helpers.target_extension(target)
        writes.value = f"Writes .{extension} · {target.fidelity} · {len(target.streams)} stream(s)"
        lines = target_helpers.notes(target)
        drops = target_helpers.dropped_stream_types(target)
        if drops:
            count = target_helpers.dropped_stream_count(target)
            target_notes.value = f"Engine drops {count} stream(s): {', '.join(drops)}. " + (
                " ".join(lines[:2]) if lines else ""
            )
            target_notes.color = theme.warn(page)
        elif lines:
            target_notes.value = " ".join(lines[:3])
            target_notes.color = theme.text_dim(page)
        else:
            target_notes.value = ""
        try:
            writes.update()
            target_notes.update()
        except Exception:
            pass

    def apply_target_codecs() -> None:
        target = targets[selected["index"]]
        for media, dropdown, allowed in (
            ("video", video, video_names),
            ("audio", audio, audio_names),
        ):
            codec = target_helpers.codec_from_args(target, media)
            if codec not in allowed:
                codec = "copy"
            dropdown.value = codec
            remember(media, codec)
        subtitle_codec = target_subtitle(target)
        subtitle.options = [
            ft.DropdownOption(key="none", text="unchanged"),
            *(
                [ft.DropdownOption(key=subtitle_codec, text=subtitle_codec)]
                if subtitle_codec
                else []
            ),
        ]
        subtitle.value = subtitle_codec or "none"
        values["subtitle"] = subtitle_codec
        page.update()

    def choose_target(event) -> None:
        selected["index"] = int(event.control.value)
        st.draft["convert_target_index"] = str(selected["index"])
        update_target_text()
        apply_target_codecs()

    container = ft.Dropdown(
        label="Target",
        value=str(current_index),
        options=[
            ft.DropdownOption(
                key=str(index),
                text=f"{item.format} · {item.fidelity} · {item.kind}",
            )
            for index, item in enumerate(targets)
        ],
        on_select=choose_target,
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
    initial_subtitle = target_subtitle(current_target)
    subtitle = ft.Dropdown(
        label="Subtitle",
        value=initial_subtitle or "none",
        options=[ft.DropdownOption(key="none", text="unchanged")]
        + (
            [ft.DropdownOption(key=initial_subtitle, text=initial_subtitle)]
            if initial_subtitle
            else []
        ),
        on_select=lambda e: values.__setitem__("subtitle", e.control.value),
    )
    update_target_text()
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
    for control in (video, audio):
        control.col = {"xs": 12, "sm": 6}
    for control in (trim_start, trim_end, frame_rate, max_frames, audio_rate, audio_channels):
        control.col = {"xs": 12, "sm": 4}
    audio_sample_format = ft.Dropdown(
        label="Audio sample format",
        value="default",
        options=[
            ft.DropdownOption(key="default", text="engine default"),
            *[
                ft.DropdownOption(key=name, text=name)
                for name in ("u8", "s16", "s24", "s32", "f32", "f64", "f32planar")
            ],
        ],
    )
    overwrite = ft.Switch(label="Overwrite existing files", value=True)
    status = ft.Text("", size=tokens.FONT_SM, color=theme.text_dim(page))

    def run(_e=None) -> None:
        if rf is None:
            return
        try:
            target = targets[selected["index"]]
            output_ext = target_helpers.target_extension(target)
            output = controller.output_for(f"{Path(st.media_path).stem}-converted", output_ext)
            video_name = video.value or None
            audio_name = audio.value or None
            disabled_list = [
                item.strip() for item in (disabled.value or "").split(",") if item.strip()
            ]
            for media in target_helpers.dropped_stream_types(target):
                if media not in disabled_list:
                    disabled_list.append(media)
            video_spec = (
                rf.StreamCodec(rf.CodecId(video_name), _pairs(video_options.value))
                if video_name and video_name != "copy"
                else None
            )
            audio_spec = (
                rf.StreamCodec(
                    rf.CodecId(audio_name),
                    _pairs(audio_options.value),
                    None
                    if audio_sample_format.value in (None, "default")
                    else audio_sample_format.value,
                )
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
                format=target.format,
                video_codec=video_spec,
                audio_codec=audio_spec,
                subtitle_codec=subtitle.value
                if subtitle.value and subtitle.value != "none"
                else None,
                video_filters=video_filters.value or None,
                filter_complex=complex_filter.value or None,
                maps=map_specs,
                disabled=disabled_list,
                overwrite=overwrite.value,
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
                target.fidelity == "copy"
                and overwrite.value
                and video_name in (None, "copy")
                and audio_name in (None, "copy")
                and not video_filters.value
                and not audio_filters.value
                and not complex_filter.value
                and not map_specs
                and not disabled_list
                and not trim_start.value
                and not trim_end.value
                and subtitle.value in (None, "none")
                and not max_frames.value.strip()
                and not frame_rate.value.strip()
                and not audio_rate.value.strip()
                and not audio_channels.value.strip()
                and not metadata.value.strip()
                and not format_options.value.strip()
                and not pixel_format.value.strip()
            ):
                controller.start_remux(st.media_path, str(output), target.format)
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
                    ft.ResponsiveRow(
                        controls=[video, audio],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
                    ),
                    subtitle,
                    writes,
                    target_notes,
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
                    ft.ResponsiveRow(
                        controls=[trim_start, trim_end, frame_rate],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
                    ),
                    ft.ResponsiveRow(
                        controls=[max_frames, audio_rate, audio_channels],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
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
                    audio_sample_format,
                    overwrite,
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
