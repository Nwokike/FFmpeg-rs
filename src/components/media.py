"""Media presentation: posters, thumbnails, media heroes and fact chips."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import chip, fmt_bitrate, fmt_bytes, fmt_duration, fmt_fps
from core import theme, tokens
from core.media import MediaFacts, MediaSession


def placeholder(
    page: ft.Page,
    *,
    height: int = tokens.POSTER_HEIGHT,
    icon: ft.IconData = ft.Icons.PERM_MEDIA_ROUNDED,
    label: str | None = None,
) -> ft.Control:
    tint = theme.primary(page)
    return ft.Container(
        height=height,
        border_radius=tokens.RADIUS_LG,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_LEFT,
            end=ft.Alignment.BOTTOM_RIGHT,
            colors=[
                ft.Colors.with_opacity(0.20, tint),
                ft.Colors.with_opacity(0.05, tint),
            ],
        ),
        border=ft.Border.all(tokens.HAIRLINE, ft.Colors.with_opacity(0.18, tint)),
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            controls=[
                ft.Icon(icon, size=tokens.ICON_XXL, color=tint),
                *(
                    [
                        ft.Text(
                            label,
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                        )
                    ]
                    if label
                    else []
                ),
            ],
            spacing=tokens.SPACE_SM,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def poster(
    page: ft.Page,
    session: MediaSession | None,
    *,
    height: int = tokens.POSTER_HEIGHT,
    on_click=None,
    show_play: bool | None = None,
) -> ft.Control:
    if session is None:
        return placeholder(page, height=height, label="Nothing selected")
    facts = session.facts
    data = session.poster
    if data is None and facts is not None and facts.is_image:
        try:
            path = Path(session.path)
            if path.stat().st_size <= 48 * 1024 * 1024:
                data = path.read_bytes()
        except OSError:
            data = None
    if data is None:
        icon = {
            "audio": ft.Icons.GRAPHIC_EQ_ROUNDED,
            "image": ft.Icons.IMAGE_OUTLINED,
            "video": ft.Icons.MOVIE_OUTLINED,
        }.get(session.kind, ft.Icons.PERM_MEDIA_ROUNDED)
        base = placeholder(page, height=height, icon=icon)
    else:
        base = ft.Container(
            height=height,
            border_radius=tokens.RADIUS_LG,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Image(src=data, fit=ft.BoxFit.COVER, expand=True),
        )

    if show_play is None:
        show_play = session.kind == "video"
    if not show_play:
        if on_click is not None:
            base.on_click = on_click
            base.ink = True
        return base

    overlay = ft.Container(
        content=ft.Container(
            content=ft.Icon(
                ft.Icons.PLAY_ARROW_ROUNDED,
                size=34,
                color=ft.Colors.WHITE,
            ),
            width=64,
            height=64,
            border_radius=32,
            bgcolor=ft.Colors.with_opacity(0.55, ft.Colors.BLACK),
            alignment=ft.Alignment.CENTER,
        ),
        alignment=ft.Alignment.CENTER,
        expand=True,
    )
    stack = ft.Stack(
        controls=[
            base,
            ft.Container(
                content=overlay,
                border_radius=tokens.RADIUS_LG,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_CENTER,
                    end=ft.Alignment.BOTTOM_CENTER,
                    colors=[ft.Colors.TRANSPARENT, ft.Colors.with_opacity(0.45, ft.Colors.BLACK)],
                ),
            ),
        ],
        expand=True,
    )
    return ft.Container(
        content=stack,
        height=height,
        border_radius=tokens.RADIUS_LG,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        on_click=on_click,
        ink=on_click is not None,
    )


def fact_chips(page: ft.Page, facts: MediaFacts | None) -> list[ft.Control]:
    if facts is None:
        return []
    chips: list[ft.Control] = []
    if facts.duration_s:
        chips.append(chip(page, fmt_duration(facts.duration_s)))
    if facts.size:
        chips.append(chip(page, fmt_bytes(facts.size)))
    if facts.width and facts.height:
        chips.append(chip(page, f"{facts.width}x{facts.height}"))
    if facts.fps:
        chips.append(chip(page, fmt_fps(facts.fps)))
    if facts.video_codec:
        chips.append(chip(page, facts.video_codec.upper()))
    elif facts.audio_codec:
        chips.append(chip(page, facts.audio_codec.upper()))
    if facts.kind == "audio":
        if facts.audio_channels:
            chips.append(chip(page, f"{facts.audio_channels} ch"))
        if facts.audio_rate:
            chips.append(chip(page, f"{facts.audio_rate / 1000:g} kHz"))
    if facts.bitrate:
        chips.append(chip(page, fmt_bitrate(facts.bitrate)))
    if facts.subtitle_count:
        chips.append(chip(page, f"{facts.subtitle_count} subtitle(s)"))
    return chips


def title_block(
    page: ft.Page,
    session: MediaSession | None,
    *,
    subtitle: str | None = None,
) -> ft.Control:
    if session is None:
        return ft.Text(
            "No media selected",
            size=tokens.FONT_LG,
            weight=ft.FontWeight.W_700,
            color=theme.text(page),
        )
    facts = session.facts
    kind = (facts.kind if facts else "file").title()
    lines = [
        ft.Text(
            session.name,
            size=tokens.FONT_LG,
            weight=ft.FontWeight.W_700,
            color=theme.text(page),
            max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
        ft.Text(
            subtitle or f"{kind} · {facts.format_name.upper() if facts else ''}".rstrip(" ·"),
            size=tokens.FONT_XS,
            color=theme.text_dim(page),
        ),
    ]
    return ft.Column(controls=lines, spacing=2, tight=True)


def media_hero(
    page: ft.Page,
    session: MediaSession | None,
    *,
    on_preview=None,
    on_change=None,
    height: int = tokens.POSTER_HEIGHT,
    show_title: bool = True,
) -> ft.Control:
    controls: list[ft.Control] = [poster(page, session, height=height, on_click=on_preview)]
    if show_title and session is not None:
        controls.append(
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            title_block(page, session, subtitle="Loaded source"),
                            ft.Container(expand=True),
                            *(
                                [
                                    ft.TextButton(
                                        "Change",
                                        icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                                        on_click=lambda _e: on_change(),
                                    )
                                ]
                                if on_change is not None
                                else []
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        spacing=tokens.SPACE_SM,
                    ),
                    ft.Row(
                        controls=fact_chips(page, session.facts),
                        wrap=True,
                        spacing=tokens.SPACE_XS,
                        run_spacing=tokens.SPACE_XS,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            )
        )
    return ft.Column(controls=controls, spacing=tokens.SPACE_MD)


def thumb(
    page: ft.Page,
    data: bytes | None,
    *,
    width: int = tokens.THUMB_W,
    height: int = tokens.THUMB_H,
    icon: ft.IconData = ft.Icons.MOVIE_OUTLINED,
) -> ft.Control:
    if data:
        return ft.Container(
            width=width,
            height=height,
            border_radius=tokens.RADIUS_SM,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Image(src=data, fit=ft.BoxFit.COVER),
        )
    return ft.Container(
        width=width,
        height=height,
        border_radius=tokens.RADIUS_SM,
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
        alignment=ft.Alignment.CENTER,
        content=ft.Icon(icon, size=tokens.ICON_MD, color=theme.primary(page)),
    )
