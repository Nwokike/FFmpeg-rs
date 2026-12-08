"""Remux: stream copy with the engine's real progress and cancellation."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, empty, section
from core import targets as target_helpers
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
    targets = [
        target
        for target in target_helpers.target_list(controller)
        if target.fidelity == "copy" and target_helpers.carries_all(target)
    ]
    if not targets:
        return empty(
            page,
            "No lossless copy target",
            "Every container the engine reports would drop a stream from this file.",
        )
    default = target_helpers.default_target(controller, targets)
    default_index = targets.index(default) if default in targets else 0
    stored = st.draft.get("remux_target_index")
    try:
        current_index = int(stored)
    except TypeError, ValueError:
        current_index = default_index
    if not 0 <= current_index < len(targets):
        current_index = default_index
    selected = {"index": current_index}

    status = ft.Text("", size=tokens.FONT_SM, color=theme.text_dim(page))
    writes = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    def update_writes() -> None:
        target = targets[selected["index"]]
        extension = target_helpers.target_extension(target)
        writes.value = f"Writes .{extension} with stream copy; every source stream is kept."
        try:
            writes.update()
        except Exception:
            pass

    def run(_e=None) -> None:
        target = targets[selected["index"]]
        output = controller.output_for(
            f"{Path(st.media_path).stem}-remux",
            target_helpers.target_extension(target),
        )
        controller.start_remux(st.media_path, str(output), target.format)
        status.value = f"Queued {output.name}"
        status.color = theme.ok(page)
        page.update()

    def choose(event) -> None:
        selected["index"] = int(event.control.value)
        st.draft["remux_target_index"] = str(selected["index"])
        update_writes()

    dropdown = ft.Dropdown(
        label="Container",
        value=str(current_index),
        options=[
            ft.DropdownOption(
                key=str(index),
                text=f"{item.format} · {item.fidelity} · {item.kind}",
            )
            for index, item in enumerate(targets)
        ],
        on_select=choose,
    )
    update_writes()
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
                            "Every source stream is kept; containers that would drop one are not listed.",
                        ),
                        dropdown,
                        writes,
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
