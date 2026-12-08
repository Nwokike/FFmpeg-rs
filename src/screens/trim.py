"""Trim: engine trim_start/trim_end, copy or re-encode."""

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
    targets = target_helpers.target_list(controller)
    if not targets:
        return empty(
            page,
            "No trim target",
            "The engine did not report a writable target for this file.",
        )
    default = target_helpers.default_target(controller, targets)
    default_index = targets.index(default) if default in targets else 0
    stored = st.draft.get("trim_target_index")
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
            st.draft.__setitem__("trim_target_index", event.control.value),
        ),
    )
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

    video.col = {"xs": 12, "sm": 6}
    audio.col = {"xs": 12, "sm": 6}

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
        st.draft["trim_target_index"] = event.control.value
        target = selected_target()
        for media, dropdown in (("video", video), ("audio", audio)):
            codec = target_helpers.codec_from_args(target, media)
            available = {option.key for option in dropdown.options}
            if codec in available:
                dropdown.value = codec
        update_target_note()
        page.update()

    container.on_select = choose_target
    update_target_note()
    status = ft.Text("", size=tokens.FONT_SM, color=theme.text_dim(page))

    def run(_e=None) -> None:
        try:
            start_s = float(start.value or 0)
            end_s = float(end.value) if end.value.strip() else None
            if end_s is not None and end_s <= start_s:
                raise ValueError("end must be after start")
            target = selected_target()
            copy = mode.value == "copy"
            if copy and target.fidelity != "copy":
                raise ValueError(
                    "Stream copy needs a copy target; choose the copy row or "
                    "switch the mode to Re-encode."
                )
            output = controller.output_for(
                f"{Path(st.media_path).stem}-trim",
                target_helpers.target_extension(target),
            )
            output_spec = rf.OutputSpec(
                str(output),
                format=target.format,
                video_codec=None if copy else rf.StreamCodec(rf.CodecId(video.value), {}),
                audio_codec=None if copy else rf.StreamCodec(rf.CodecId(audio.value), {}),
                disabled=target_helpers.dropped_stream_types(target),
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
                        container,
                        target_note,
                        ft.Row(controls=[start, end], spacing=tokens.SPACE_SM),
                        mode,
                        ft.ResponsiveRow(
                            controls=[video, audio],
                            spacing=tokens.SPACE_SM,
                            run_spacing=tokens.SPACE_SM,
                        ),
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
