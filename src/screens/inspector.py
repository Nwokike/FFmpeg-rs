"""Inspector: streams, metadata and chapters for the selected file."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, chip, empty, fmt_bytes, fmt_duration, section
from core import theme, tokens


def _stream_card(page: ft.Page, index: int, stream) -> ft.Control:
    media = str(stream.media_type)
    codec = str(stream.codec_id)
    facts: list[ft.Control] = [chip(page, media), chip(page, codec)]
    if getattr(stream, "width", 0) or getattr(stream, "height", 0):
        facts.append(chip(page, f"{stream.width}x{stream.height}"))
    if getattr(stream, "pixel_format", None):
        facts.append(chip(page, str(stream.pixel_format)))
    if getattr(stream, "sample_rate", 0):
        facts.append(chip(page, f"{stream.sample_rate} Hz"))
    if getattr(stream, "channels", 0):
        facts.append(chip(page, f"{stream.channels} ch"))
    if getattr(stream, "language", None):
        facts.append(chip(page, str(stream.language)))
    if getattr(stream, "name", None):
        facts.append(chip(page, str(stream.name)))
    disposition = getattr(stream, "disposition", None)
    if disposition and getattr(disposition, "default", None):
        facts.append(chip(page, "default", theme.ok(page)))
    return card(
        page,
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            f"Stream {index}",
                            size=tokens.FONT_SM,
                            weight=ft.FontWeight.BOLD,
                            color=theme.text(page),
                        ),
                        ft.Container(expand=True),
                        ft.Text(
                            f"duration {fmt_duration(getattr(stream, 'duration', None))}",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                        ),
                    ]
                ),
                ft.Row(controls=facts, wrap=True, spacing=tokens.SPACE_XS),
            ],
            spacing=tokens.SPACE_SM,
        ),
    )


def build_inspector(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    if not st.media_path or st.probe is None:
        return empty(
            page,
            "No media loaded",
            "Choose a file to inspect its container, streams, metadata and chapters.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN,
                on_click=lambda _e: page.run_task(controller.pick_media, "inspector"),
            ),
        )

    path = Path(st.media_path)
    facts: list[ft.Control] = [chip(page, st.probe.format_name)]
    with __import__("contextlib").suppress(OSError):
        facts.append(chip(page, fmt_bytes(path.stat().st_size)))
    facts.append(chip(page, f"{len(st.probe.streams)} stream(s)"))

    streams = st.streams or st.probe.streams
    controls: list[ft.Control] = [
        card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        path.name,
                        size=tokens.FONT_LG,
                        weight=ft.FontWeight.BOLD,
                        color=theme.text(page),
                        selectable=True,
                    ),
                    ft.Text(
                        str(path.parent),
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                        selectable=True,
                    ),
                    ft.Row(controls=facts, wrap=True, spacing=tokens.SPACE_XS),
                    ft.Row(
                        controls=[
                            ft.FilledButton(
                                "Convert",
                                icon=ft.Icons.TRANSFORM_ROUNDED,
                                on_click=lambda _e: controller.navigate("convert"),
                            ),
                            ft.OutlinedButton(
                                "Targets",
                                icon=ft.Icons.ALT_ROUTE,
                                on_click=lambda _e: controller.navigate("targets"),
                            ),
                            ft.OutlinedButton(
                                "Remux",
                                icon=ft.Icons.SWAP_HORIZ,
                                on_click=lambda _e: controller.navigate("remux"),
                            ),
                        ],
                        wrap=True,
                        spacing=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        section(page, "Streams"),
    ]
    for index, stream in enumerate(streams):
        controls.append(_stream_card(page, index, stream))
    for index, metadata in enumerate(st.stream_metadata):
        items = metadata.items()
        if not items:
            continue
        controls.append(section(page, f"Stream {index} metadata"))
        controls.append(
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            f"{key}: {value}",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                            selectable=True,
                        )
                        for key, value in items
                    ],
                    spacing=tokens.SPACE_XS,
                ),
            )
        )
    if st.chapters:
        controls.append(section(page, "Chapters"))
        for chapter in st.chapters:
            title = getattr(chapter, "title", None) or f"Chapter {chapter.id}"
            controls.append(
                card(
                    page,
                    ft.Row(
                        controls=[
                            ft.Text(title, size=tokens.FONT_SM, color=theme.text(page)),
                            ft.Container(expand=True),
                            ft.Text(
                                f"{chapter.start_in(1000) / 1000:.2f}s - "
                                f"{chapter.end_in(1000) / 1000:.2f}s",
                                size=tokens.FONT_XS,
                                color=theme.text_dim(page),
                            ),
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
