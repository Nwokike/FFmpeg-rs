"""Compress to a target size with a single-pass bitrate budget."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import (
    card,
    empty,
    fmt_bytes,
    fmt_duration,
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

_PRESETS = (
    ("WhatsApp", 16),
    ("Discord", 25),
    ("Email", 10),
    ("Custom", 0),
)


def _even(value: int) -> int:
    value = max(2, int(value))
    return value if value % 2 == 0 else value + 1


def _find_video_target(controller, preferred=("mp4", "mkv", "ts")):
    if controller.state.media is None:
        return None
    targets = target_helpers.target_list(controller)
    for wanted in preferred:
        for target in targets:
            if target.format == wanted and getattr(target, "kind", "video") != "audio":
                return target
    for target in targets:
        if getattr(target, "kind", "video") == "video":
            return target
    return None


def _encoder(controller, names=("h264", "hevc", "vp9")):
    try:
        codecs = controller.engine.codecs()
    except Exception:
        return None
    by_name = {codec.name: codec for codec in codecs if codec.can_encode}
    for name in names:
        if name in by_name:
            return by_name[name]
    for codec in codecs:
        if codec.can_encode and str(codec.media_type).rsplit(".", 1)[-1] == "video":
            return codec
    return None


def build_compress(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or not session.facts or not session.facts.is_video:
        return empty(
            page,
            "Choose a video first",
            "Compress works on video files. Pick one from this device, the camera or a URL.",
            ft.FilledButton(
                "Choose video",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("compress"),
            ),
            icon=ft.Icons.COMPRESS_ROUNDED,
        )
    if rf is None:
        return empty(page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not loaded.")
    facts = session.facts
    duration = facts.duration_s
    target = _find_video_target(
        controller,
        ("mkv", "mp4", "ts") if facts.subtitle_count else ("mp4", "mkv", "ts"),
    )
    codec = _encoder(controller)
    if target is None or codec is None:
        return empty(
            page,
            "No video output available",
            "The engine did not report a writable video target for this file.",
        )

    target_size = {"value": 16}
    resolution = {"value": "Auto"}
    codec_choice = {"value": codec.name}
    summary = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))
    estimate = ft.Text("", size=tokens.FONT_SM, color=theme.text(page))
    warning = ft.Text("", size=tokens.FONT_XXS, color=theme.warn(page))

    def codec_options() -> list[ft.DropdownOption]:
        try:
            return [
                ft.DropdownOption(
                    key=item.name,
                    text=f"{item.name.upper()} · {item.long_name or 'video'}",
                )
                for item in controller.engine.codecs()
                if item.can_encode and str(item.media_type).rsplit(".", 1)[-1] == "video"
            ]
        except Exception:
            return []

    size_slider = ft.Slider(
        min=2,
        max=100,
        divisions=98,
        value=16,
        label="{value} MB",
        active_color=theme.primary(page),
        on_change=lambda _e: recalc(),
    )
    codec_dropdown = ft.Dropdown(
        label="Video codec",
        value=codec.name,
        options=codec_options(),
        on_select=lambda e: (codec_choice.__setitem__("value", e.control.value), recalc()),
    )
    resolution_dropdown = ft.Dropdown(
        label="Resolution",
        value="Auto",
        options=[
            ft.DropdownOption(key="Auto", text="Auto (recommended)"),
            ft.DropdownOption(key="720p", text="720p"),
            ft.DropdownOption(key="1080p", text="1080p"),
            ft.DropdownOption(key="Original", text="Keep original size"),
        ],
        on_select=lambda e: (resolution.__setitem__("value", e.control.value), recalc()),
    )

    def budget() -> tuple[int, int]:
        audio_kbps = 128 if target_size["value"] > 8 else 96
        if duration and duration > 0:
            total_kbps = int(target_size["value"] * 8 * 1024 * 1024 / duration / 1000)
        else:
            total_kbps = 0
        video_kbps = max(80, total_kbps - audio_kbps) if total_kbps else 0
        return video_kbps, audio_kbps

    def recalc() -> None:
        target_size["value"] = int(size_slider.value or 16)
        video_kbps, audio_kbps = budget()
        if not duration:
            summary.value = (
                "This file does not declare a duration, so a target size cannot be estimated."
            )
            summary.color = theme.warn(page)
            estimate.value = ""
            warning.value = ""
            try:
                summary.update()
                estimate.update()
                warning.update()
            except Exception:
                pass
            return
        summary.value = (
            f"Target {target_size['value']} MB · {fmt_duration(duration)} · "
            f"video ≈ {video_kbps} kbps · audio {audio_kbps} kbps"
        )
        summary.color = theme.text_dim(page)
        estimate.value = f"Original {fmt_bytes(facts.size)} → target {target_size['value']} MB"
        target_bytes = target_size["value"] * 1024 * 1024
        if facts.size <= target_bytes:
            warning.value = (
                "This file is already smaller than the target; output may be similar or larger."
            )
        elif video_kbps <= 120:
            warning.value = "That target is very small for this duration. Lower the resolution or accept soft picture quality."
        else:
            warning.value = ""
        try:
            summary.update()
            estimate.update()
            warning.update()
        except Exception:
            pass

    def choose_preset(value: int) -> None:
        if value:
            size_slider.value = value
            target_size["value"] = value
            recalc()

    def run(_event=None) -> None:
        video_kbps, audio_kbps = budget()
        if not duration:
            controller.show_snack("This file does not declare a duration; try Remux or Convert")
            return
        try:
            width_filter = None
            if resolution["value"] == "720p":
                height = 720
                width_filter = f"scale=-1:{height}"
            elif resolution["value"] == "1080p":
                width_filter = "scale=-1:1080"
            elif resolution["value"] == "Auto":
                if target_size["value"] <= 10:
                    width_filter = "scale=-1:480"
                elif target_size["value"] <= 25:
                    width_filter = "scale=-1:720"
                else:
                    width_filter = "scale=-1:1080"
            video = rf.StreamCodec(
                rf.CodecId(codec_choice["value"]),
                {"b": f"{video_kbps}k", "preset": "fast"},
            )
            audio = (
                rf.StreamCodec(rf.CodecId("aac"), {"b": f"{audio_kbps}k"})
                if facts.has_audio
                else None
            )
            disabled = list(target_helpers.dropped_stream_types(target))
            if facts.subtitle_count and target.format in ("mp4", "mov"):
                disabled.append("subtitle")
            disabled = list(dict.fromkeys(disabled))
            output = controller.output_for(
                f"{Path(session.path).stem}-compressed",
                target_helpers.target_extension(target),
            )
            spec = rf.TranscodeSpec(
                [rf.InputSpec(session.path)],
                [
                    rf.OutputSpec(
                        str(output),
                        format=target.format,
                        video_codec=video,
                        audio_codec=audio,
                        video_filters=width_filter,
                        audio_rate=48000 if facts.has_audio else None,
                        disabled=disabled,
                        overwrite=True,
                    )
                ],
            )
            controller.start_transcode(spec, session.path, str(output), label="Compress")
        except Exception as exc:
            controller.show_snack(f"Could not start compression: {exc}")

    chips_row = ft.Row(
        controls=[
            ft.TextButton(
                f"{label} {value} MB",
                on_click=lambda _e, v=value: choose_preset(v),
            )
            for label, value in _PRESETS
            if value
        ],
        wrap=True,
        spacing=tokens.SPACE_XS,
    )
    recalc()
    controls = [
        section_header(
            page,
            "Compress",
            "Single-pass bitrate target. The engine cannot do two-pass, so treat the size as approximate.",
            action=ft.TextButton(
                "Change",
                icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                on_click=lambda _e: controller.request_media("compress"),
            ),
        ),
        media_ui.media_hero(
            page, session, height=170, on_preview=lambda _e: controller.open_media_preview()
        ),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        "Target size",
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    chips_row,
                    size_slider,
                    summary,
                    estimate,
                    warning,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        "Picture",
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    ft.ResponsiveRow(
                        controls=[codec_dropdown, resolution_dropdown],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
                    ),
                    ft.Text(
                        "H.264 is the most compatible. HEVC can look better at the same size "
                        "but takes longer and is not supported by every player.",
                        size=tokens.FONT_XXS,
                        color=theme.text_dim(page),
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        primary_button(
            page,
            "Compress video",
            icon=ft.Icons.COMPRESS_ROUNDED,
            on_click=run,
            expand=True,
        ),
    ]
    return screen(page, controls)
