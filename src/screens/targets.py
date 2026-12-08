"""Targets: every container the engine can write from this input."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, chip, empty, section
from core import theme, tokens


def _stream_line(stream) -> str:
    source = getattr(stream, "source_codec", None)
    source_name = str(source) if source is not None else "?"
    action = getattr(stream, "action", "")
    if action == "transcode":
        target = getattr(stream, "to", None)
        return f"{source_name} → {target}" if target is not None else f"{source_name} transcode"
    if action == "drop":
        return f"{source_name} dropped"
    return f"{source_name} copy"


def build_targets(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    if not st.media_path or st.targets is None:
        return empty(
            page,
            "No target plan",
            "Choose a file first; the engine will list every container it can write.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN,
                on_click=lambda _e: page.run_task(controller.pick_media, "targets"),
            ),
        )
    plan = st.targets
    controls: list[ft.Control] = [
        ft.Text(
            Path(st.media_path).name,
            size=tokens.FONT_LG,
            weight=ft.FontWeight.BOLD,
            color=theme.text(page),
        ),
        ft.Text(
            f"{len(plan.targets)} target(s) from {plan.source_format or 'this input'}",
            size=tokens.FONT_SM,
            color=theme.text_dim(page),
        ),
        section(page, "Targets", "Ranked by the engine, best first"),
    ]
    for target in plan.targets:
        streams = ", ".join(_stream_line(stream) for stream in target.streams)
        details: list[ft.Control] = [
            ft.Row(
                controls=[
                    ft.Text(
                        target.format,
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.BOLD,
                        color=theme.text(page),
                    ),
                    chip(page, target.kind),
                    chip(
                        page,
                        target.fidelity,
                        theme.ok(page) if target.fidelity == "copy" else theme.primary(page),
                    ),
                ],
                spacing=tokens.SPACE_XS,
            ),
            ft.Text(
                f".{target.extension} · {streams}",
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
            *[ft.Text(note, size=tokens.FONT_XS, color=theme.warn(page)) for note in target.notes],
        ]
        if target.args:
            details.append(
                ft.Text(
                    " ".join(target.args),
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                    selectable=True,
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                )
            )
        controls.append(
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Column(controls=details, spacing=tokens.SPACE_XS, expand=True),
                                ft.IconButton(
                                    icon=ft.Icons.TRANSFORM_ROUNDED,
                                    tooltip="Open Convert",
                                    on_click=lambda _e, fmt=target.format: _open_convert(
                                        controller, fmt
                                    ),
                                ),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.START,
                        )
                    ]
                ),
            )
        )
    return ft.Column(
        controls=controls,
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def _open_convert(controller, target_format: str) -> None:
    controller.state.draft["convert_container"] = target_format
    controller.navigate("convert")
