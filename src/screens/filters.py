"""Filters: validated video and audio chains plus the output codecs."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, empty, field, section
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
    muxers = [fmt for fmt in controller.engine.formats() if fmt.can_mux]
    current = st.draft.get("filter_container") or st.probe.format_name
    if current not in {fmt.name for fmt in muxers}:
        current = muxers[0].name
    fmt = next(item for item in muxers if item.name == current)
    ext = fmt.extensions[0] if fmt.extensions else "mkv"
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
            output = controller.output_for(f"{Path(st.media_path).stem}-filtered", ext)
            spec = rf.TranscodeSpec(
                [rf.InputSpec(st.media_path)],
                [
                    rf.OutputSpec(
                        str(output),
                        format=current,
                        video_codec=rf.StreamCodec(rf.CodecId(video_codec.value), {})
                        if video_chain
                        else None,
                        audio_codec=rf.StreamCodec(rf.CodecId(audio_codec.value), {})
                        if audio_chain
                        else None,
                        video_filters=video_chain or None,
                        audio_filters=audio_chain or None,
                        overwrite=True,
                    )
                ],
            )
            controller.start_transcode(spec, st.media_path, str(output))
            status.value = f"Queued {output.name}"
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
