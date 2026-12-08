"""Filters: validated video and audio chains plus the output codecs."""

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

_VIDEO_PRESETS = (
    ("none", ""),
    ("scale 1280x720", "scale=1280:720"),
    ("scale 1920x1080", "scale=1920:1080"),
    ("crop 640x480", "crop=640:480"),
    ("horizontal flip", "hflip"),
    ("vertical flip", "vflip"),
    ("rotate 90", "transpose=1"),
    ("grayscale", "gray"),
    ("negate", "negate"),
    ("yuv420p", "format=yuv420p"),
)
_AUDIO_PRESETS = (
    ("none", ""),
    ("volume -6 dB", "volume=-6dB"),
    ("volume 0.5", "volume=0.5"),
    ("resample 48000", "aresample=48000"),
    ("pass-through", "anull"),
)


def build_filters(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    if not st.media_path or st.probe is None:
        return empty(
            page,
            "No media loaded",
            "Choose a file to build a filter chain.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN,
                on_click=lambda _e: page.run_task(controller.pick_media, "filters"),
            ),
        )
    if rf is None:
        return empty(
            page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not installed."
        )
    targets = target_helpers.target_list(controller)
    if not targets:
        return empty(
            page,
            "No filter target",
            "The engine did not report a writable target for this file.",
        )
    default = target_helpers.default_target(controller, targets)
    default_index = targets.index(default) if default in targets else 0
    stored = st.draft.get("filter_target_index")
    try:
        current_index = int(stored)
    except TypeError, ValueError:
        current_index = default_index
    if not 0 <= current_index < len(targets):
        current_index = default_index
    selected = {"index": current_index}

    def selected_target():
        return targets[selected["index"]]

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
        on_select=lambda event: (
            selected.__setitem__("index", int(event.control.value)),
            st.draft.__setitem__("filter_target_index", event.control.value),
        ),
    )
    video_preset = ft.Dropdown(
        label="Video preset",
        value="none",
        options=[ft.DropdownOption(key=label, text=label) for label, _ in _VIDEO_PRESETS],
    )
    audio_preset = ft.Dropdown(
        label="Audio preset",
        value="none",
        options=[ft.DropdownOption(key=label, text=label) for label, _ in _AUDIO_PRESETS],
    )
    video_custom = field(page, "Additional video filter")
    audio_custom = field(page, "Additional audio filter")
    video_codec = ft.Dropdown(
        label="Video codec",
        value="h264",
        options=[
            ft.DropdownOption(key=c.name, text=c.name)
            for c in controller.engine.codecs()
            if c.can_encode and str(c.media_type) == "video"
        ],
    )
    audio_codec = ft.Dropdown(
        label="Audio codec",
        value="aac",
        options=[
            ft.DropdownOption(key=c.name, text=c.name)
            for c in controller.engine.codecs()
            if c.can_encode and str(c.media_type) == "audio"
        ],
    )

    target_note = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    def update_target_note() -> None:
        drops = target_helpers.dropped_stream_types(selected_target())
        target_note.value = f"Engine drops: {', '.join(drops)}" if drops else ""
        target_note.color = theme.warn(page) if drops else theme.text_dim(page)
        try:
            target_note.update()
        except Exception:
            pass

    def choose_target(event) -> None:
        selected["index"] = int(event.control.value)
        st.draft["filter_target_index"] = event.control.value
        target = selected_target()
        for media, dropdown in (("video", video_codec), ("audio", audio_codec)):
            codec = target_helpers.codec_from_args(target, media)
            available = {option.key for option in dropdown.options}
            if codec in available:
                dropdown.value = codec
        update_target_note()
        page.update()

    container.on_select = choose_target
    update_target_note()
    status = ft.Text("", size=tokens.FONT_SM, color=theme.text_dim(page))
    video_map = dict(_VIDEO_PRESETS)
    audio_map = dict(_AUDIO_PRESETS)

    def run(_e=None) -> None:
        try:
            video_chain = ",".join(
                part
                for part in (video_map.get(video_preset.value, ""), video_custom.value.strip())
                if part
            )
            audio_chain = ",".join(
                part
                for part in (audio_map.get(audio_preset.value, ""), audio_custom.value.strip())
                if part
            )
            controller.engine.filter_validate(video_chain or None, audio_chain or None)
            details = []
            video_stream = next(
                (
                    stream
                    for stream in st.streams
                    if str(getattr(stream, "media_type", "")) == "video"
                ),
                None,
            )
            if video_chain and video_stream is not None:
                dims = rf.FilterChain(video_chain).output_dims(
                    int(getattr(video_stream, "width", 0) or 0),
                    int(getattr(video_stream, "height", 0) or 0),
                )
                if dims[0] and dims[1]:
                    details.append(f"{dims[0]}x{dims[1]}")
            if audio_chain:
                rate = rf.AudioFilterChain(audio_chain).resample_target()
                if rate:
                    details.append(f"{rate} Hz")
            target = selected_target()
            subtitle_codec = target_helpers.codec_from_args(target, "subtitle")
            if subtitle_codec in (None, "copy"):
                subtitle_codec = None
            output = controller.output_for(
                f"{Path(st.media_path).stem}-filtered",
                target_helpers.target_extension(target),
            )
            spec = rf.TranscodeSpec(
                [rf.InputSpec(st.media_path)],
                [
                    rf.OutputSpec(
                        str(output),
                        format=target.format,
                        subtitle_codec=subtitle_codec,
                        video_codec=rf.StreamCodec(rf.CodecId(video_codec.value), {})
                        if video_chain
                        else None,
                        audio_codec=rf.StreamCodec(rf.CodecId(audio_codec.value), {})
                        if audio_chain
                        else None,
                        video_filters=video_chain or None,
                        audio_filters=audio_chain or None,
                        disabled=target_helpers.dropped_stream_types(target),
                        overwrite=True,
                    )
                ],
            )
            controller.start_transcode(spec, st.media_path, str(output))
            suffix = f" · {' · '.join(details)}" if details else ""
            status.value = f"Queued {output.name}{suffix}"
            status.color = theme.ok(page)
            page.update()
        except Exception as exc:
            status.value = str(exc)
            status.color = theme.warn(page)
            page.update()

    return ft.Column(
        controls=[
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
                        section(
                            page,
                            "Video chain",
                            "Only rff-filter's implemented filters are offered.",
                        ),
                        container,
                        target_note,
                        video_preset,
                        video_custom,
                        video_codec,
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
            card(
                page,
                ft.Column(
                    controls=[
                        section(page, "Audio chain"),
                        audio_preset,
                        audio_custom,
                        audio_codec,
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
            ft.FilledButton(
                "Run filters",
                icon=ft.Icons.TUNE_ROUNDED,
                height=tokens.CONTROL_LG,
                on_click=run,
            ),
            status,
        ],
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
