"""Remux: change container, keep every stream, real progress and cancel."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import card, empty, primary_button, screen, section_header
from core import targets as target_helpers
from core import theme, tokens


def build_remux(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or session.facts is None:
        return empty(
            page,
            "Choose media first",
            "Remux changes the container without re-encoding the streams.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("remux"),
            ),
            icon=ft.Icons.SWAP_HORIZ,
        )
    targets = [
        target
        for target in target_helpers.target_list(controller)
        if getattr(target, "fidelity", "") == "copy" and target_helpers.carries_all(target)
    ]
    if not targets:
        return empty(
            page,
            "No lossless target",
            "Every container the engine reports would drop a stream from this file, "
            "so a lossless remux is not offered.",
        )
    default = target_helpers.default_target(controller, targets)
    default_index = targets.index(default) if default in targets else 0
    selected = {"index": default_index}
    status = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))
    target_host = ft.Column(spacing=tokens.SPACE_SM)

    def cards() -> None:
        controls: list[ft.Control] = []
        for index, target in enumerate(targets):
            chosen = index == selected["index"]
            controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Text(
                                    target.format.upper(),
                                    size=tokens.FONT_XXS,
                                    weight=ft.FontWeight.W_700,
                                    color=theme.on_primary(page) if chosen else theme.primary(page),
                                ),
                                width=54,
                                height=38,
                                border_radius=tokens.RADIUS_SM,
                                bgcolor=theme.primary(page)
                                if chosen
                                else ft.Colors.with_opacity(
                                    tokens.OPACITY_MEDIUM, theme.primary(page)
                                ),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        f".{target_helpers.target_extension(target)}",
                                        size=tokens.FONT_SM,
                                        weight=ft.FontWeight.W_600,
                                        color=theme.text(page),
                                    ),
                                    ft.Text(
                                        f"{len(getattr(target, 'streams', []) or [])} stream(s) kept",
                                        size=tokens.FONT_XXS,
                                        color=theme.text_dim(page),
                                    ),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Icon(
                                ft.Icons.CHECK_CIRCLE_ROUNDED
                                if chosen
                                else ft.Icons.RADIO_BUTTON_UNCHECKED,
                                color=theme.primary(page) if chosen else theme.text_faint(page),
                                size=tokens.ICON_MD,
                            ),
                        ],
                        spacing=tokens.SPACE_MD,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=tokens.SPACE_MD,
                    border_radius=tokens.RADIUS_MD,
                    bgcolor=theme.surface_alt(page) if chosen else theme.surface(page),
                    border=ft.Border.all(
                        tokens.BORDER_WIDTH_EMPHASIS if chosen else tokens.HAIRLINE,
                        theme.primary(page) if chosen else theme.border(page),
                    ),
                    ink=True,
                    on_click=lambda _e, i=index: choose(i),
                )
            )
        host = ft.ResponsiveRow(
            controls=[ft.Container(content=item, col={"xs": 12, "sm": 6}) for item in controls],
            spacing=tokens.SPACE_SM,
            run_spacing=tokens.SPACE_SM,
        )
        target_host.controls = [host]
        try:
            target_host.update()
        except Exception:
            pass

    def choose(index: int) -> None:
        selected["index"] = index
        cards()

    def run(_event=None) -> None:
        target = targets[selected["index"]]
        output = controller.output_for(
            f"{Path(session.path).stem}-remux",
            target_helpers.target_extension(target),
        )
        controller.start_remux(session.path, str(output), target.format)
        status.value = f"Queued {output.name}"
        status.color = theme.ok(page)
        page.update()

    cards()
    controls = [
        section_header(
            page,
            "Remux",
            "No quality loss: the engine copies packets into a new container",
            action=ft.TextButton(
                "Change",
                icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                on_click=lambda _e: controller.request_media("remux"),
            ),
        ),
        media_ui.media_hero(
            page, session, height=160, on_preview=lambda _e: controller.open_media_preview()
        ),
        target_host,
        card(
            page,
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.BOLT_ROUNDED,
                                color=theme.primary(page),
                                size=tokens.ICON_MD,
                            ),
                            ft.Text(
                                "Remux is the one operation with real progress and cancel in engine 0.9.9.",
                                size=tokens.FONT_XS,
                                color=theme.text_dim(page),
                                expand=True,
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    )
                ]
            ),
        ),
        primary_button(
            page,
            "Remux",
            icon=ft.Icons.PLAY_ARROW_ROUNDED,
            on_click=run,
            expand=True,
        ),
        status,
    ]
    return screen(page, controls)
