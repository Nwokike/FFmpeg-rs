"""Targets: every container the engine can write from this input."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, chip, empty, section
from core import theme, tokens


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
        section(page, "Targets", "Every container the engine can write from this input"),
    ]
    for index, target in enumerate(plan.targets):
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
                f".{target.extension} · {target.stream_summary()}",
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
            *[
                ft.Text(note, size=tokens.FONT_XS, color=theme.warn(page))
                for note in target.notes[:3]
            ],
            *(
                [
                    ft.Text(
                        f"… {len(target.notes) - 3} more engine note(s)",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    )
                ]
                if len(target.notes) > 3
                else []
            ),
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
                                    on_click=lambda _e, item=index: _open_convert(controller, item),
                                ),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.START,
                        )
                    ]
                ),
            )
        )
    return ft.Container(
        content=ft.Column(
            controls=[
                *controls,
                ft.Container(height=tokens.NAV_BAR_CLEARANCE),
            ],
            spacing=tokens.SPACE_SM,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
        padding=ft.Padding.only(
            left=tokens.SCREEN_PADDING,
            right=tokens.SCREEN_PADDING,
            top=tokens.SCREEN_PADDING,
        ),
        expand=True,
    )


def _open_convert(controller, target_index: int) -> None:
    controller.state.draft["convert_target_index"] = str(target_index)
    controller.navigate("convert")
