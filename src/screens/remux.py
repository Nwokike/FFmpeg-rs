"""Remux: stream copy with the engine's real progress and cancellation."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, empty, section
from core import theme, tokens


def build_remux(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    if not st.media_path or st.probe is None:
        return empty(
            page,
            "No media loaded",
            "Choose a file to remux without re-encoding.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN,
                on_click=lambda _e: page.run_task(controller.pick_media, "remux"),
            ),
        )
    muxers = [fmt for fmt in controller.engine.formats() if fmt.can_mux]
    if not muxers:
        return empty(page, "No muxer", "This engine build has no writable container.")
    current = st.draft.get("remux_container") or st.probe.format_name
    if current not in {fmt.name for fmt in muxers}:
        current = muxers[0].name
    fmt = next(item for item in muxers if item.name == current)
    ext = fmt.extensions[0] if fmt.extensions else "mkv"
    status = ft.Text("", size=tokens.FONT_SM, color=theme.text_dim(page))

    def run(_e=None) -> None:
        output = controller.output_for(f"{Path(st.media_path).stem}-remux", ext)
        controller.start_remux(st.media_path, str(output), current)
        status.value = f"Queued {output.name}"
        status.color = theme.ok(page)
        page.update()

    dropdown = ft.Dropdown(
        label="Container",
        value=current,
        options=[
            ft.DropdownOption(key=item.name, text=f"{item.name} ({', '.join(item.extensions)})")
            for item in muxers
        ],
        on_select=lambda e: st.draft.__setitem__("remux_container", e.control.value),
    )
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
                            "Stream copy",
                            "Metadata and chapters travel through the muxer; bytes are untouched.",
                        ),
                        dropdown,
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
            ft.FilledButton(
                "Run remux",
                icon=ft.Icons.PLAY_ARROW_ROUNDED,
                height=tokens.CONTROL_LG,
                on_click=run,
            ),
            ft.Text(
                "Remux is the one operation with real progress and cancellation in engine 0.9.9.",
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
            status,
        ],
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
