"""Details: everything the engine knows about the loaded media."""

from __future__ import annotations

import flet as ft

from components import media as media_ui
from components.ui import (
    card,
    chip,
    empty,
    fmt_bitrate,
    fmt_bytes,
    fmt_duration,
    fmt_fps,
    kv,
    screen,
    section_header,
)
from core import theme, tokens
from core.media import (
    chapter_rows,
    metadata_rows,
    stream_detail_rows,
    stream_label,
)


def _report(controller) -> str:
    session = controller.state.media
    if session is None:
        return ""
    facts = session.facts
    lines = [
        "Remade FFmpeg media report",
        f"File: {session.path}",
        f"Format: {facts.format_name}",
        f"Kind: {facts.kind}",
        f"Size: {fmt_bytes(facts.size)}",
        f"Duration: {fmt_duration(facts.duration_s)}",
        f"Bitrate: {fmt_bitrate(facts.bitrate)}",
    ]
    if facts.width and facts.height:
        lines.append(
            f"Video: {facts.video_codec} {facts.width}x{facts.height} @ {fmt_fps(facts.fps)}"
        )
    if facts.audio_codec:
        lines.append(f"Audio: {facts.audio_codec} {facts.audio_channels} ch {facts.audio_rate} Hz")
    for index, stream in enumerate(session.streams):
        lines.append(f"Stream {index}: {stream_label(stream, index)}")
    for index, metadata in enumerate(session.metadata):
        rows = metadata_rows(metadata)
        if rows:
            lines.append(f"Stream {index} metadata:")
            lines.extend(f"  {key}: {value}" for key, value in rows)
    if session.chapters:
        lines.append("Chapters:")
        lines.extend(
            f"  {title} {start:.2f}-{end:.2f}s"
            for title, start, end in chapter_rows(session.chapters)
        )
    if session.targets is not None:
        targets = list(getattr(session.targets, "targets", []) or [])
        lines.append(f"Targets: {len(targets)}")
        lines.extend(f"  {target.format} · {target.kind} · {target.fidelity}" for target in targets)
    return "\n".join(lines)


def build_inspector(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or session.facts is None:
        return empty(
            page,
            "No media loaded",
            "Pick a file, take a photo or record audio to see everything the engine knows.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("inspector"),
            ),
            icon=ft.Icons.ANALYTICS_OUTLINED,
        )
    facts = session.facts
    facts_row: list[ft.Control] = [
        chip(page, facts.format_name.upper()),
        chip(page, fmt_bytes(facts.size)),
        chip(page, fmt_duration(facts.duration_s)),
        chip(page, fmt_bitrate(facts.bitrate)),
    ]
    if facts.width and facts.height:
        facts_row.append(chip(page, f"{facts.width}x{facts.height}"))
    if facts.fps:
        facts_row.append(chip(page, fmt_fps(facts.fps)))
    if facts.video_codec:
        facts_row.append(chip(page, facts.video_codec.upper()))
    if facts.audio_codec:
        facts_row.append(chip(page, facts.audio_codec.upper()))
    if facts.subtitle_count:
        facts_row.append(chip(page, f"{facts.subtitle_count} subtitle stream(s)"))

    actions = ft.Row(
        controls=[
            ft.FilledButton(
                "Convert",
                icon=ft.Icons.TRANSFORM_ROUNDED,
                on_click=lambda _e: controller.navigate("convert"),
            ),
            ft.OutlinedButton(
                "Remux",
                icon=ft.Icons.SWAP_HORIZ,
                on_click=lambda _e: controller.navigate("remux"),
            ),
            ft.TextButton(
                "Copy report",
                icon=ft.Icons.COPY_ROUNDED,
                on_click=lambda _e: page.run_task(controller.copy_text, _report(controller)),
            ),
        ],
        wrap=True,
        spacing=tokens.SPACE_SM,
    )

    controls: list[ft.Control] = [
        section_header(
            page,
            "Details",
            "The engine's probe, streams, metadata and chapters",
            action=ft.TextButton(
                "Change",
                icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                on_click=lambda _e: controller.request_media("inspector"),
            ),
        ),
        media_ui.media_hero(
            page,
            session,
            height=190,
            on_preview=lambda _e: controller.open_media_preview(),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Row(controls=facts_row, wrap=True, spacing=tokens.SPACE_XS),
                    actions,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
    ]

    for index, stream in enumerate(session.streams or []):
        rows = stream_detail_rows(stream)
        controls.append(
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    stream_label(stream, index),
                                    size=tokens.FONT_SM,
                                    weight=ft.FontWeight.W_700,
                                    color=theme.text(page),
                                    expand=True,
                                ),
                            ],
                        ),
                        *[kv(page, label, value, selectable=True) for label, value in rows],
                    ],
                    spacing=tokens.SPACE_XS,
                ),
            )
        )
        metadata = session.metadata[index] if index < len(session.metadata) else None
        meta_rows = metadata_rows(metadata) if metadata is not None else []
        if meta_rows:
            controls.append(
                card(
                    page,
                    ft.Column(
                        controls=[
                            ft.Text(
                                "Metadata",
                                size=tokens.FONT_XS,
                                weight=ft.FontWeight.W_700,
                                color=theme.text_faint(page),
                            ),
                            *[kv(page, key, value, selectable=True) for key, value in meta_rows],
                        ],
                        spacing=tokens.SPACE_XS,
                    ),
                )
            )

    chapters = chapter_rows(session.chapters)
    if chapters:
        controls.append(
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            "Chapters",
                            size=tokens.FONT_XS,
                            weight=ft.FontWeight.W_700,
                            color=theme.text_faint(page),
                        ),
                        *[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        title,
                                        size=tokens.FONT_XS,
                                        color=theme.text(page),
                                        expand=True,
                                    ),
                                    ft.Text(
                                        f"{fmt_duration(start)} - {fmt_duration(end)}",
                                        size=tokens.FONT_XXS,
                                        color=theme.text_dim(page),
                                    ),
                                ]
                            )
                            for title, start, end in chapters
                        ],
                    ],
                    spacing=tokens.SPACE_XS,
                ),
            )
        )

    targets = list(getattr(session.targets, "targets", []) or [])
    if targets:
        controls.append(
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    "Engine targets",
                                    size=tokens.FONT_MD,
                                    weight=ft.FontWeight.W_600,
                                    color=theme.text(page),
                                    expand=True,
                                ),
                                ft.TextButton(
                                    "Open Targets",
                                    on_click=lambda _e: controller.navigate("targets"),
                                ),
                            ]
                        ),
                        ft.Text(
                            f"{len(targets)} output plans reported for this file. "
                            "Open Targets to inspect every declared drop and argument.",
                            size=tokens.FONT_XXS,
                            color=theme.text_dim(page),
                        ),
                        ft.Row(
                            controls=[
                                chip(page, f"{target.format} · {target.kind} · {target.fidelity}")
                                for target in targets[:12]
                            ],
                            wrap=True,
                            spacing=tokens.SPACE_XS,
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            )
        )
    return screen(page, controls)
