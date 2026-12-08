"""Trim: engine trim_start/trim_end, copy or re-encode."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, empty, field, section
from core import theme, tokens

try:
    import remade_ffmpeg as rf
except Exception:
    rf = None


def build_trim(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    if not st.media_path or st.probe is None:
        return empty(
            page,
            "No media loaded",
            "Choose a file to trim.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN,
                on_click=lambda _e: page.run_task(controller.pick_media, "trim"),
            ),
        )
    if rf is None:
        return empty(
            page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not installed."
        )
    muxers = [fmt for fmt in controller.engine.formats() if fmt.can_mux]
    current = st.draft.get("trim_container") or st.probe.format_name
    if current not in {fmt.name for fmt in muxers}:
        current = muxers[0].name
    fmt = next(item for item in muxers if item.name == current)
    ext = fmt.extensions[0] if fmt.extensions else "mkv"
    start = field(page, "Start (seconds)", "0")
    end = field(page, "End (seconds)", "")
    mode = ft.Dropdown(
        label="Mode",
        value="copy",
        options=[
            ft.DropdownOption(key="copy", text="Stream copy (no progress/cancel)"),
            ft.DropdownOption(key="encode", text="Re-encode (no progress/cancel)"),
        ],
    )
    video = ft.Dropdown(
        label="Video codec",
        value="h264",
        options=[
            ft.DropdownOption(key=c.name, text=c.name)
            for c in controller.engine.codecs()
            if c.can_encode and str(c.media_type) == "video"
        ],
    )
    audio = ft.Dropdown(
        label="Audio codec",
        value="aac",
        options=[
            ft.DropdownOption(key=c.name, text=c.name)
            for c in controller.engine.codecs()
            if c.can_encode and str(c.media_type) == "audio"
        ],
    )
    status = ft.Text("", size=tokens.FONT_SM, color=theme.text_dim(page))

    def run(_e=None) -> None:
        try:
            start_s = float(start.value or 0)
            end_s = float(end.value) if end.value.strip() else None
            if end_s is not None and end_s <= start_s:
                raise ValueError("end must be after start")
            output = controller.output_for(f"{Path(st.media_path).stem}-trim", ext)
            copy = mode.value == "copy"
            output_spec = rf.OutputSpec(
                str(output),
                format=current,
                video_codec=None if copy else rf.StreamCodec(rf.CodecId(video.value), {}),
                audio_codec=None if copy else rf.StreamCodec(rf.CodecId(audio.value), {}),
                overwrite=True,
                trim_start=start_s,
                trim_end=end_s,
            )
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
                        section(page, "Window"),
                        ft.Row(controls=[start, end], spacing=tokens.SPACE_SM),
                        mode,
                        ft.Row(controls=[video, audio], spacing=tokens.SPACE_SM, wrap=True),
                        ft.Text(
                            "Trim runs through transcode, so engine 0.9.9 gives no "
                            "progress or cancel here. Remux is the cancellable path.",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
            ft.FilledButton(
                "Run trim",
                icon=ft.Icons.CONTENT_CUT_ROUNDED,
                height=tokens.CONTROL_LG,
                on_click=run,
            ),
            status,
        ],
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
