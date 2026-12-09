"""Trim: see the source, drag the range, then cut it."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.media_preview import video_uri
from components.ui import (
    card,
    empty,
    field,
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


def build_trim(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or session.facts is None:
        return empty(
            page,
            "Choose a clip first",
            "Trim works on video or audio. Pick a source and drag the range.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("trim"),
            ),
            icon=ft.Icons.CONTENT_CUT_ROUNDED,
        )
    if rf is None:
        return empty(page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not loaded.")
    facts = session.facts
    if not (facts.has_video or facts.has_audio):
        return empty(page, "Nothing to trim", "This file has no audio or video streams.")
    duration = facts.duration_s or 0.0
    targets = [
        target
        for target in target_helpers.target_list(controller)
        if (facts.has_video and getattr(target, "kind", "") == "video")
        or (not facts.has_video and getattr(target, "kind", "") == "audio")
    ]
    if not targets:
        return empty(page, "No trim target", "The engine did not report an output for this file.")
    default = target_helpers.default_target(controller, targets)
    default_index = targets.index(default) if default in targets else 0
    mode = {"value": "Precise"}
    selected = {"index": default_index}

    summary = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))
    target_dd = ft.Dropdown(
        label="Output format",
        value=str(default_index),
        options=[
            ft.DropdownOption(
                key=str(index),
                text=f"{item.format.upper()} · {getattr(item, 'fidelity', '')}",
            )
            for index, item in enumerate(targets)
        ],
        on_select=lambda event: choose_target(int(event.control.value)),
    )
    start_field = field(page, "Start (seconds)", "0")
    end_field = field(page, "End (seconds)", f"{duration:g}" if duration else "")
    mode_control = ft.SegmentedButton(
        segments=[
            ft.Segment(value="Fast copy", label=ft.Text("Fast copy"), icon=ft.Icons.BOLT_ROUNDED),
            ft.Segment(value="Precise", label=ft.Text("Precise"), icon=ft.Icons.HD_ROUNDED),
        ],
        selected=["Precise"],
        allow_multiple_selection=False,
        show_selected_icon=False,
        on_change=lambda event: choose_mode(next(iter(event.control.selected))),
    )
    note = ft.Text("", size=tokens.FONT_XXS, color=theme.text_dim(page))

    preview_host = ft.Column(spacing=tokens.SPACE_SM)
    video = None
    if facts.has_video:
        try:
            from flet_video import Video, VideoMedia
        except ImportError:
            preview_host.controls = [
                ft.Text("Video preview is not installed in this build.", color=theme.text_dim(page))
            ]
        else:
            video = Video(
                playlist=[VideoMedia(video_uri(session.path))],
                autoplay=False,
                fit=ft.BoxFit.CONTAIN,
                muted=False,
            )
            preview_host.controls = [
                ft.Container(
                    content=video,
                    height=220,
                    border_radius=tokens.RADIUS_LG,
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    bgcolor=ft.Colors.BLACK,
                )
            ]
    else:
        preview_host.controls = [media_ui.poster(page, session, height=180, show_play=False)]

    if duration:
        slider = ft.RangeSlider(
            min=0,
            max=max(1.0, duration),
            start_value=0,
            end_value=duration,
            divisions=min(1000, max(20, int(duration))),
            label="{start} - {end}",
            on_change=lambda event: sync_from_slider(
                event.control.start_value, event.control.end_value
            ),
            active_color=theme.primary(page),
        )
    else:
        slider = None

    def sync_from_slider(start_value: float, end_value: float) -> None:
        start_field.value = f"{start_value:.3f}"
        end_field.value = f"{end_value:.3f}"
        update_summary()
        page.update()

    def choose_target(index: int) -> None:
        selected["index"] = index
        update_summary()

    def choose_mode(value: str) -> None:
        mode["value"] = value
        update_summary()

    def update_summary() -> None:
        start = float(start_field.value or 0)
        end = float(end_field.value) if (end_field.value or "").strip() else None
        if end is not None and end <= start:
            summary.value = "End must be after start"
            summary.color = theme.danger(page)
        else:
            length = (end - start) if end is not None else None
            summary.value = (
                f"{'Fast stream copy' if mode['value'] == 'Fast copy' else 'Frame-accurate re-encode'} · "
                f"{fmt_duration(length) if length else fmt_duration(duration)} selected"
            )
            summary.color = theme.text_dim(page)
        target = targets[selected["index"]]
        if mode["value"] == "Fast copy" and getattr(target, "fidelity", "") != "copy":
            note.value = "Fast copy needs a lossless target. Pick a copy row or switch to Precise."
            note.color = theme.warn(page)
        else:
            note.value = ""
        try:
            summary.update()
            note.update()
        except Exception:
            pass

    def run(_event=None) -> None:
        try:
            start = float(start_field.value or 0)
            end = float(end_field.value) if (end_field.value or "").strip() else None
            if end is not None and end <= start:
                raise ValueError("end must be after start")
            target = targets[selected["index"]]
            copy = mode["value"] == "Fast copy"
            if copy and getattr(target, "fidelity", "") != "copy":
                raise ValueError("Fast copy needs a lossless target")
            video_codec = None
            audio_codec = None
            if not copy:
                video_name = target_helpers.codec_from_args(target, "video")
                audio_name = target_helpers.codec_from_args(target, "audio")
                if facts.has_video and video_name and video_name != "copy":
                    video_codec = rf.StreamCodec(rf.CodecId(video_name), {})
                if facts.has_audio and audio_name and audio_name != "copy":
                    audio_codec = rf.StreamCodec(rf.CodecId(audio_name), {})
            output = controller.output_for(
                f"{Path(session.path).stem}-trim",
                target_helpers.target_extension(target),
            )
            spec = rf.TranscodeSpec(
                [rf.InputSpec(session.path)],
                [
                    rf.OutputSpec(
                        str(output),
                        format=target.format,
                        video_codec=video_codec,
                        audio_codec=audio_codec,
                        disabled=target_helpers.dropped_stream_types(target),
                        overwrite=True,
                        trim_start=start,
                        trim_end=end,
                    )
                ],
            )
            controller.start_transcode(spec, session.path, str(output), label="Trim")
        except Exception as exc:
            controller.show_snack(str(exc))

    for control in (start_field, end_field):
        control.on_change = lambda _e: update_summary()
    update_summary()
    controls = [
        section_header(
            page,
            "Trim",
            "Drag the range, then choose fast copy or a precise re-encode",
            action=ft.TextButton(
                "Change",
                icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                on_click=lambda _e: controller.request_media("trim"),
            ),
        ),
        preview_host,
        card(
            page,
            ft.Column(
                controls=[
                    *([slider] if slider is not None else []),
                    ft.ResponsiveRow(
                        controls=[start_field, end_field],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
                    ),
                    mode_control,
                    target_dd,
                    summary,
                    note,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        primary_button(
            page,
            "Trim clip",
            icon=ft.Icons.CONTENT_CUT_ROUNDED,
            on_click=run,
            expand=True,
        ),
    ]
    return screen(page, controls)
