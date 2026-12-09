"""Catalog: the live codec, container and conversion registries."""

from __future__ import annotations

import flet as ft

from components.ui import card, section
from core import theme, tokens


def _codec_rows(controller) -> list[ft.Control]:
    page = controller.page
    rows: list[ft.Control] = []
    for codec in controller.engine.codecs():
        bits = [str(codec.media_type)]
        if codec.can_decode:
            bits.append("decode")
        if codec.can_encode:
            bits.append("encode")
        rows.append(
            ft.ListTile(
                dense=True,
                content_padding=0,
                title=ft.Text(
                    f"{codec.name} — {codec.long_name}",
                    size=tokens.FONT_SM,
                    color=theme.text(page),
                ),
                subtitle=ft.Text(" · ".join(bits), size=tokens.FONT_XS, color=theme.text_dim(page)),
            )
        )
    return rows


def _format_rows(controller) -> list[ft.Control]:
    page = controller.page
    rows: list[ft.Control] = []
    for fmt in controller.engine.formats():
        bits = [str(ext) for ext in fmt.extensions]
        if fmt.can_demux:
            bits.append("read")
        if fmt.can_mux:
            bits.append("write")
        rows.append(
            ft.ListTile(
                dense=True,
                content_padding=0,
                title=ft.Text(
                    f"{fmt.name} — {fmt.long_name}",
                    size=tokens.FONT_SM,
                    color=theme.text(page),
                ),
                subtitle=ft.Text(
                    " · ".join(bits) or "no registered extensions",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                ),
            )
        )
    return rows


def _matrix_rows(controller) -> list[ft.Control]:
    page = controller.page
    rows: list[ft.Control] = []
    for support in controller.engine.matrix():
        modes = []
        if support.can_read:
            modes.append("read")
        if support.can_write:
            modes.append("write")
        rows.append(
            ft.ListTile(
                dense=True,
                content_padding=0,
                title=ft.Text(
                    support.format,
                    size=tokens.FONT_SM,
                    color=theme.text(page),
                ),
                subtitle=ft.Text(
                    f"{' / '.join(modes) or 'none'} · "
                    f"video {len(support.video)} · audio {len(support.audio)} · "
                    f"subtitle {len(support.subtitle)}"
                    + (" · still image" if support.still_image else ""),
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                ),
            )
        )
    return rows


def build_catalog(controller) -> ft.Control:
    page = controller.page
    codecs = controller.engine.codecs()
    formats = controller.engine.formats()
    extensions = controller.engine.readable_extensions()
    matrix = controller.engine.matrix()
    controls: list[ft.Control] = [
        ft.Text(
            f"{len(codecs)} codecs · {len(formats)} containers · "
            f"{len(extensions)} readable extensions",
            size=tokens.FONT_SM,
            color=theme.text_dim(page),
        ),
        card(
            page,
            ft.ExpansionTile(
                title=ft.Text(
                    f"Codecs ({len(codecs)})",
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                ),
                controls=[ft.Column(controls=_codec_rows(controller), spacing=0)],
            ),
        ),
        card(
            page,
            ft.ExpansionTile(
                title=ft.Text(
                    f"Containers ({len(formats)})",
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                ),
                controls=[ft.Column(controls=_format_rows(controller), spacing=0)],
            ),
        ),
        card(
            page,
            ft.ExpansionTile(
                title=ft.Text(
                    f"Conversion matrix ({len(matrix)})",
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                ),
                controls=[ft.Column(controls=_matrix_rows(controller), spacing=0)],
            ),
        ),
        section(page, "Readable extensions"),
        ft.Text(
            " ".join(extensions),
            size=tokens.FONT_XS,
            color=theme.text_dim(page),
            selectable=True,
        ),
    ]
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
