"""Convert: pick a target, a quality, and go; every engine field stays reachable."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import (
    card,
    empty,
    field,
    primary_button,
    screen,
    section_header,
)
from core import targets as target_helpers
from core import theme, tokens

try:
    import remade_ffmpeg as rf
except Exception:
    rf = None

_QUICK_FORMATS = ("mp4", "mkv", "mp3", "flac", "wav", "png", "gif")
_QUALITY = ("High", "Balanced", "Small", "Custom")


def _pairs(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in (text or "").split(","):
        key, sep, value = item.partition("=")
        if sep and key.strip():
            result[key.strip()] = value.strip()
    return result


def _rate(text: str):
    text = (text or "").strip()
    if not text:
        return None
    if "/" in text:
        num, den = text.split("/", 1)
        return int(num), int(den)
    value = float(text)
    return (int(value), 1) if value.is_integer() else (round(value * 1000), 1000)


def _encoders(controller, media_type: str) -> list:
    try:
        return [
            codec
            for codec in controller.engine.codecs()
            if codec.can_encode and str(codec.media_type).rsplit(".", 1)[-1] == media_type
        ]
    except Exception:
        return []


def _target_option(target) -> tuple[str, str]:
    return (
        str(target.format),
        f"{target.format.upper()} · {getattr(target, 'fidelity', '')} · {getattr(target, 'kind', '')}",
    )


def build_convert(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or session.facts is None:
        return empty(
            page,
            "Choose media first",
            "Pick a video, audio file or photo and Convert will show every output the engine can write.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("convert"),
            ),
            icon=ft.Icons.TRANSFORM_ROUNDED,
        )
    if rf is None:
        return empty(page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not loaded.")
    facts = session.facts
    targets = target_helpers.target_list(controller)
    if not targets:
        return empty(
            page,
            "No output target",
            "The engine did not report a writable output for this file.",
        )
    default = target_helpers.default_target(controller, targets)
    default_index = targets.index(default) if default in targets else 0
    stored = st.draft.get("convert_target_index")
    try:
        current_index = int(stored)
    except TypeError, ValueError:
        current_index = default_index
    if not 0 <= current_index < len(targets):
        current_index = default_index

    state = {
        "index": current_index,
        "quality": "Balanced",
        "resolution": "Original",
        "keep_audio": facts.has_audio,
    }

    video_codecs = _encoders(controller, "video")
    audio_codecs = _encoders(controller, "audio")
    video_names = ["copy"] + [item.name for item in video_codecs]
    audio_names = ["copy"] + [item.name for item in audio_codecs]

    target_dd = ft.Dropdown(
        label="Output format",
        value=str(current_index),
        options=[
            ft.DropdownOption(key=str(index), text=_target_option(target)[1])
            for index, target in enumerate(targets)
        ],
        on_select=lambda event: choose_target(int(event.control.value)),
    )
    quick_row = ft.Row(spacing=tokens.SPACE_XS, wrap=True)
    fidelity = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))
    video_dd = ft.Dropdown(
        label="Video codec",
        value="copy",
        options=[ft.DropdownOption(key=name, text=name) for name in video_names],
    )
    audio_dd = ft.Dropdown(
        label="Audio codec",
        value="copy",
        options=[ft.DropdownOption(key=name, text=name) for name in audio_names],
    )
    subtitle_dd = ft.Dropdown(
        label="Subtitle",
        value="none",
        options=[ft.DropdownOption(key="none", text="Unchanged / none")],
    )
    resolution_dd = ft.Dropdown(
        label="Resolution",
        value="Original",
        options=[
            ft.DropdownOption(key="Original", text="Keep source"),
            ft.DropdownOption(key="1080p", text="1080p"),
            ft.DropdownOption(key="720p", text="720p"),
            ft.DropdownOption(key="480p", text="480p"),
        ],
        on_select=lambda event: state.__setitem__("resolution", event.control.value),
    )
    quality_row = ft.Row(spacing=tokens.SPACE_XS, wrap=True)
    trim_start = field(page, "Trim start (seconds)", "0")
    trim_end = field(page, "Trim end (seconds)")
    video_filters = field(page, "Extra video filters", hint="crop=...,hflip")
    audio_filters = field(page, "Extra audio filters", hint="volume=-6dB,aresample=48000")
    complex_filter = field(page, "Filter complex", hint="overlay=10:10")
    frame_rate = field(page, "Frame rate", hint="24, 29.97 or 30000/1001")
    max_frames = field(page, "Max video frames")
    audio_rate = field(page, "Audio sample rate", hint="48000")
    audio_channels = ft.Dropdown(
        label="Channels",
        value="keep",
        options=[
            ft.DropdownOption(key="keep", text="Keep source"),
            ft.DropdownOption(key="1", text="Mono"),
            ft.DropdownOption(key="2", text="Stereo"),
        ],
    )
    audio_sample = ft.Dropdown(
        label="Sample format",
        value="default",
        options=[
            ft.DropdownOption(key="default", text="Engine default"),
            *[
                ft.DropdownOption(key=name, text=name)
                for name in ("u8", "s16", "s24", "s32", "f32", "f64", "f32planar")
            ],
        ],
    )
    pixel_format = field(page, "Pixel format", hint="yuv420p")
    maps = field(page, "Stream maps", hint="0:v,0:a")
    metadata = field(page, "Metadata", hint="title=...,artist=...")
    format_options = field(page, "Container options", hint="movflags=+faststart")
    video_options = field(page, "Video codec options", hint="crf=23,preset=medium")
    audio_options = field(page, "Audio codec options", hint="b=192k")
    input_format = field(page, "Force input format", hint="mp4, mkv, ts…")
    overwrite = ft.Switch(label="Overwrite an existing output", value=True)
    status = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    def selected_target():
        return targets[state["index"]]

    def quality_options() -> dict[str, str]:
        if state["quality"] == "Custom":
            return _pairs(video_options.value)
        video_name = video_dd.value
        if video_name in (None, "copy"):
            return {}
        table = {"High": "20", "Balanced": "23", "Small": "28"}
        crf = table.get(state["quality"], "23")
        if video_name in ("h264", "hevc"):
            preset = {"High": "slow", "Balanced": "medium", "Small": "fast"}[state["quality"]]
            return {"crf": crf, "preset": preset}
        if video_name in ("vp9", "av1", "avif", "jpeg", "mjpeg", "png", "webp", "gif"):
            return {"crf": crf} if video_name in ("vp9", "av1", "avif") else {}
        return {}

    def target_codec(media: str) -> str | None:
        codec = target_helpers.codec_from_args(selected_target(), media)
        if codec:
            return codec
        if media == "video" and video_codecs:
            return video_codecs[0].name
        if media == "audio" and audio_codecs:
            return audio_codecs[0].name
        return None

    def refresh_quality() -> None:
        quality_row.controls = [
            ft.Container(
                content=ft.Text(
                    label,
                    size=tokens.FONT_XS,
                    color=theme.on_primary(page) if state["quality"] == label else theme.text(page),
                    weight=ft.FontWeight.W_600,
                ),
                padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                border_radius=tokens.RADIUS_PILL,
                bgcolor=theme.primary(page)
                if state["quality"] == label
                else theme.surface_alt(page),
                ink=True,
                on_click=lambda _e, value=label: choose_quality(value),
            )
            for label in _QUALITY
        ]
        try:
            quality_row.update()
        except Exception:
            pass

    def choose_quality(label: str) -> None:
        state["quality"] = label
        refresh_quality()

    def refresh_quick() -> None:
        buttons = []
        for wanted in _QUICK_FORMATS:
            match = next(
                (
                    index
                    for index, target in enumerate(targets)
                    if target.format == wanted
                    or wanted in (getattr(target, "extensions", None) or [])
                ),
                None,
            )
            if match is None:
                continue
            selected = match == state["index"]
            buttons.append(
                ft.Container(
                    content=ft.Text(
                        wanted.upper(),
                        size=tokens.FONT_XXS,
                        weight=ft.FontWeight.W_700,
                        color=theme.on_primary(page) if selected else theme.text(page),
                    ),
                    padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                    border_radius=tokens.RADIUS_SM,
                    bgcolor=theme.primary(page) if selected else theme.surface_alt(page),
                    border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
                    ink=True,
                    on_click=lambda _e, i=match: choose_target(i),
                )
            )
        quick_row.controls = buttons
        try:
            quick_row.update()
        except Exception:
            pass

    def choose_target(index: int) -> None:
        state["index"] = index
        st.draft["convert_target_index"] = str(index)
        target_dd.value = str(index)
        target = selected_target()
        target_video = target_helpers.codec_from_args(target, "video")
        target_audio = target_helpers.codec_from_args(target, "audio")
        target_subtitle = target_helpers.codec_from_args(target, "subtitle")
        video_dd.value = (
            target_video
            if target_video in video_names
            else ("copy" if "copy" in video_names else video_names[0])
        )
        audio_dd.value = (
            target_audio
            if target_audio in audio_names
            else ("copy" if "copy" in audio_names else audio_names[0])
        )
        subtitle_dd.options = [
            ft.DropdownOption(key="none", text="Unchanged / none"),
            *(
                [ft.DropdownOption(key=target_subtitle, text=target_subtitle)]
                if target_subtitle and target_subtitle != "copy"
                else []
            ),
        ]
        subtitle_dd.value = (
            target_subtitle if target_subtitle and target_subtitle != "copy" else "none"
        )
        drops = target_helpers.dropped_stream_types(target)
        fidelity.value = (
            f"Writes .{target_helpers.target_extension(target)} · "
            f"{getattr(target, 'fidelity', '')} · "
            f"{len(getattr(target, 'streams', []) or [])} stream(s)"
            + (f" · drops {', '.join(drops)}" if drops else "")
        )
        fidelity.color = theme.warn(page) if drops else theme.text_dim(page)
        refresh_quick()
        page.update()

    def run(_event=None) -> None:
        try:
            target = selected_target()
            extension = target_helpers.target_extension(target)
            output = controller.output_for(f"{Path(session.path).stem}-converted", extension)
            video_name = video_dd.value
            audio_name = audio_dd.value
            disabled = [
                item.strip() for item in target_helpers.dropped_stream_types(target) if item.strip()
            ]
            if not state["keep_audio"] and "audio" not in disabled:
                disabled.append("audio")
            video_spec = None
            if video_name and video_name != "copy":
                options = quality_options()
                if video_name == "h264" or video_name == "hevc":
                    options = {**quality_options(), **_pairs(video_options.value)}
                else:
                    options = _pairs(video_options.value) or quality_options()
                video_spec = rf.StreamCodec(rf.CodecId(video_name), options)
            audio_spec = None
            if audio_name and audio_name != "copy":
                audio_spec = rf.StreamCodec(
                    rf.CodecId(audio_name),
                    _pairs(audio_options.value) or {"b": "192k"},
                    None if audio_sample.value in (None, "default") else audio_sample.value,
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
            filters = [
                part
                for part in (
                    f"scale=-1:{ {'1080p': 1080, '720p': 720, '480p': 480}.get(state['resolution'], '') }"
                    if state["resolution"] != "Original"
                    else "",
                    video_filters.value.strip(),
                )
                if part
            ]
            spec = rf.OutputSpec(
                str(output),
                format=target.format,
                video_codec=video_spec,
                audio_codec=audio_spec,
                subtitle_codec=subtitle_dd.value
                if subtitle_dd.value and subtitle_dd.value != "none"
                else None,
                video_filters=",".join(filters) or None,
                audio_filters=audio_filters.value or None,
                filter_complex=complex_filter.value or None,
                maps=map_specs,
                disabled=disabled,
                overwrite=overwrite.value,
                max_video_frames=int(max_frames.value)
                if (max_frames.value or "").strip()
                else None,
                trim_start=float(trim_start.value or 0)
                if (trim_start.value or "").strip()
                else None,
                trim_end=float(trim_end.value) if (trim_end.value or "").strip() else None,
                frame_rate=_rate(frame_rate.value),
                audio_rate=int(audio_rate.value) if (audio_rate.value or "").strip() else None,
                audio_channels=None
                if audio_channels.value == "keep"
                else int(audio_channels.value),
                metadata=_pairs(metadata.value),
                format_options=_pairs(format_options.value),
                pixel_format=pixel_format.value or None,
            )
            inputs = [rf.InputSpec(session.path, input_format.value or None)]
            run_spec = rf.TranscodeSpec(inputs, [spec])
            copy_like = (
                target_helpers.codec_from_args(target, "video") in (None, "copy")
                and target.fidelity == "copy"
                and video_name == "copy"
                and audio_name == "copy"
                and not filters
                and not audio_filters.value
                and not complex_filter.value
                and not map_specs
                and not disabled
                and not (trim_start.value or "").strip()
                and not (trim_end.value or "").strip()
                and not (frame_rate.value or "").strip()
                and not (max_frames.value or "").strip()
                and not (audio_rate.value or "").strip()
                and audio_channels.value == "keep"
                and not (audio_filters.value or "").strip()
                and not (metadata.value or "").strip()
                and not (format_options.value or "").strip()
                and not (pixel_format.value or "").strip()
                and not (input_format.value or "").strip()
                and subtitle_dd.value in (None, "none")
            )
            if copy_like:
                controller.start_remux(session.path, str(output), target.format)
            else:
                controller.start_transcode(run_spec, session.path, str(output), label="Convert")
            status.value = f"Queued {output.name}"
            status.color = theme.ok(page)
        except Exception as exc:
            status.value = str(exc)
            status.color = theme.danger(page)
        try:
            page.update()
        except Exception:
            pass

    choose_target(current_index)
    refresh_quality()

    advanced = ft.ExpansionTile(
        title=ft.Text(
            "Advanced engine options",
            size=tokens.FONT_SM,
            weight=ft.FontWeight.W_600,
            color=theme.text(page),
        ),
        subtitle=ft.Text(
            "Filters, maps, metadata, frame rate and container options",
            size=tokens.FONT_XXS,
            color=theme.text_dim(page),
        ),
        controls=[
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
            video_filters,
            audio_filters,
            complex_filter,
            pixel_format,
            audio_sample,
            maps,
            metadata,
            format_options,
            video_options,
            audio_options,
            input_format,
            overwrite,
        ],
        maintain_state=True,
        text_color=theme.text(page),
        collapsed_text_color=theme.text(page),
        icon_color=theme.primary(page),
        collapsed_icon_color=theme.text_dim(page),
    )

    return screen(
        page,
        [
            section_header(
                page,
                "Convert",
                "The engine's targets, with a simple quality layer on top",
                action=ft.TextButton(
                    "Change",
                    icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                    on_click=lambda _e: controller.request_media("convert"),
                ),
            ),
            media_ui.media_hero(
                page, session, height=170, on_preview=lambda _e: controller.open_media_preview()
            ),
            card(
                page,
                ft.Column(
                    controls=[
                        target_dd,
                        quick_row,
                        fidelity,
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            "Quality",
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(page),
                        ),
                        quality_row,
                        ft.ResponsiveRow(
                            controls=[resolution_dd, video_dd, audio_dd],
                            spacing=tokens.SPACE_SM,
                            run_spacing=tokens.SPACE_SM,
                        ),
                        ft.Row(
                            controls=[
                                ft.Switch(
                                    value=state["keep_audio"],
                                    on_change=lambda e: state.__setitem__(
                                        "keep_audio", bool(e.control.value)
                                    ),
                                ),
                                ft.Text(
                                    "Keep audio",
                                    size=tokens.FONT_XS,
                                    color=theme.text_dim(page),
                                ),
                            ],
                            spacing=tokens.SPACE_SM,
                        ),
                        subtitle_dd,
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
            card(page, advanced),
            primary_button(
                page,
                "Convert",
                icon=ft.Icons.PLAY_ARROW_ROUNDED,
                on_click=run,
                expand=True,
            ),
            status,
        ],
    )
