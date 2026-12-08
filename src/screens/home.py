"""Home: choose media, engine status, studio tools and recent jobs."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, chip, fmt_bytes, section
from core import theme, tokens
from core.assets import app_icon_svg
from core.constants import APP_NAME

_TOOLS = (
    ("convert", "Convert", "Container, codec, filters", ft.Icons.TRANSFORM_ROUNDED),
    ("remux", "Remux", "Lossless stream copy", ft.Icons.SWAP_HORIZ),
    ("trim", "Trim", "Cut a time range", ft.Icons.CONTENT_CUT_ROUNDED),
    ("filters", "Filters", "Scale, crop, audio chain", ft.Icons.TUNE_ROUNDED),
    ("inspector", "Inspector", "Streams, metadata, chapters", ft.Icons.ANALYTICS_OUTLINED),
    ("targets", "Targets", "Every output this file can become", ft.Icons.ALT_ROUTE),
    ("catalog", "Catalog", "Codecs and containers", ft.Icons.LIBRARY_BOOKS_OUTLINED),
    ("console", "Console", "FFmpeg command cells", ft.Icons.TERMINAL_ROUNDED),
    ("capture", "Capture", "Camera or microphone", ft.Icons.VIDEOCAM),
)
_MEDIA_TOOLS = {"convert", "remux", "trim", "filters", "inspector", "targets"}


def _open_capture(controller) -> None:
    from screens.capture import show_capture_chooser

    show_capture_chooser(controller)


def _tile(controller, key: str, name: str, desc: str, icon: str) -> ft.Control:
    page = controller.page
    enabled = key not in _MEDIA_TOOLS or bool(controller.state.media_path)
    color = theme.primary(page) if enabled else theme.text_dim(page)

    def open_tool(_e=None) -> None:
        if key == "capture":
            _open_capture(controller)
        elif key in _MEDIA_TOOLS and not controller.state.media_path:
            page.run_task(controller.pick_media, key)
        else:
            controller.navigate(key)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Container(
                    content=ft.Icon(icon, size=tokens.ICON_LG, color=color),
                    padding=tokens.SPACE_SM,
                    border_radius=tokens.RADIUS_MD,
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_CHIP, color),
                ),
                ft.Text(name, size=tokens.FONT_MD, weight=ft.FontWeight.BOLD, color=color),
                ft.Text(
                    desc,
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
            ],
            spacing=tokens.SPACE_SM,
            tight=True,
        ),
        padding=tokens.SPACE_MD,
        col={"xs": 6, "sm": 4, "md": 3},
        bgcolor=theme.surface(page),
        border=ft.Border.all(1, theme.border(page)),
        border_radius=tokens.RADIUS_LG,
        ink=enabled,
        on_click=open_tool,
    )


def _media_card(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    name = Path(st.media_path).name if st.media_path else "No media selected"
    facts: list[ft.Control] = []
    if st.probe is not None:
        facts.append(chip(page, st.probe.format_name))
        facts.append(chip(page, f"{len(st.probe.streams)} stream(s)"))
    if st.media_path and Path(st.media_path).is_file():
        facts.append(chip(page, fmt_bytes(Path(st.media_path).stat().st_size)))
    return card(
        page,
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.MOVIE_OUTLINED,
                            size=tokens.ICON_LG,
                            color=theme.primary(page),
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(
                                    name,
                                    size=tokens.FONT_MD,
                                    weight=ft.FontWeight.BOLD,
                                    color=theme.text(page),
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                                ft.Text(
                                    f"{APP_NAME} engine input",
                                    size=tokens.FONT_XS,
                                    color=theme.text_dim(page),
                                ),
                            ],
                            spacing=0,
                            expand=True,
                        ),
                        ft.TextButton(
                            "Change",
                            on_click=lambda _e: page.run_task(controller.pick_media, None),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                ),
                ft.Row(controls=facts, wrap=True, spacing=tokens.SPACE_XS)
                if facts
                else ft.Container(),
            ],
            spacing=tokens.SPACE_SM,
        ),
    )


def _hero(controller) -> ft.Control:
    page = controller.page
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Image(
                    src=app_icon_svg(),
                    width=tokens.ICON_HERO,
                    height=tokens.ICON_HERO,
                    fit=ft.BoxFit.CONTAIN,
                    color=None if theme.is_light(page) else theme.WHITE,
                    color_blend_mode=ft.BlendMode.SRC_IN,
                ),
                ft.Text(
                    "Media, entirely on this device",
                    size=tokens.FONT_XL,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Inspect, convert, remux, trim and filter video, audio and images on-device.",
                    size=tokens.FONT_SM,
                    color=theme.text_dim(page),
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Row(
                    controls=[
                        ft.FilledButton(
                            "Choose media",
                            icon=ft.Icons.FOLDER_OPEN,
                            height=tokens.CONTROL_LG,
                            on_click=lambda _e: page.run_task(controller.pick_media, "inspector"),
                        ),
                        ft.OutlinedButton(
                            "Capture",
                            icon=ft.Icons.VIDEOCAM,
                            height=tokens.CONTROL_LG,
                            on_click=lambda _e: _open_capture(controller),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                    wrap=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            spacing=tokens.SPACE_SM,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=tokens.SPACE_LG,
        border_radius=tokens.RADIUS_LG,
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_LIGHT, theme.primary(page)),
        border=ft.Border.all(1, ft.Colors.with_opacity(tokens.OPACITY_BORDER, theme.primary(page))),
        alignment=ft.Alignment.CENTER,
    )


def _recent(controller) -> ft.Control:
    page = controller.page
    jobs = controller.state.jobs[:3]
    if not jobs:
        return ft.Container()
    rows: list[ft.Control] = [
        ft.ListTile(
            dense=True,
            content_padding=0,
            leading=ft.Icon(
                ft.Icons.CHECK_CIRCLE if job.status == "completed" else ft.Icons.SCHEDULE,
                color=theme.ok(page) if job.status == "completed" else theme.text_dim(page),
                size=tokens.ICON_SM,
            ),
            title=ft.Text(
                f"{job.op} · {Path(job.output_path).name}",
                size=tokens.FONT_SM,
                color=theme.text(page),
            ),
            subtitle=ft.Text(job.message, size=tokens.FONT_XS, color=theme.text_dim(page)),
            on_click=lambda _e: controller.select_tab(2),
        )
        for job in jobs
    ]
    return card(page, ft.Column(controls=[section(page, "Recent"), *rows], spacing=0))


def build_home(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    controls: list[ft.Control] = [
        _hero(controller),
        *([_media_card(controller)] if st.media_path else []),
        section(page, "Studio"),
        ft.ResponsiveRow(
            controls=[_tile(controller, key, name, desc, icon) for key, name, desc, icon in _TOOLS],
            spacing=tokens.SPACE_SM,
            run_spacing=tokens.SPACE_SM,
        ),
    ]
    if st.engine_error:
        controls.insert(
            0,
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            "Engine module not loaded",
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.BOLD,
                            color=theme.warn(page),
                        ),
                        ft.Text(st.engine_error, size=tokens.FONT_XS, color=theme.text_dim(page)),
                    ],
                    spacing=tokens.SPACE_XS,
                ),
            ),
        )
    if st.error:
        controls.append(
            card(
                page,
                ft.Text(st.error, size=tokens.FONT_SM, color=theme.warn(page), selectable=True),
            )
        )
    controls.append(_recent(controller))
    controls.append(controller.ads.banner("home"))
    return ft.Column(
        controls=controls,
        spacing=tokens.SPACE_LG,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
