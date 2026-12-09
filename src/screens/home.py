"""Home: bring in media, see it, and pick the next action."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import card, fmt_bytes, screen, section_header
from core import theme, tokens

_TOOL_GROUPS = (
    (
        "Edit",
        (
            (
                "convert",
                "Convert",
                "Container, codec, quality",
                ft.Icons.TRANSFORM_ROUNDED,
                theme.ACCENT_BLUE,
            ),
            (
                "compress",
                "Compress",
                "Fit a chat or email limit",
                ft.Icons.COMPRESS_ROUNDED,
                theme.ACCENT_CYAN,
            ),
            (
                "trim",
                "Trim",
                "Cut exactly the part you want",
                ft.Icons.CONTENT_CUT_ROUNDED,
                theme.ACCENT_AMBER,
            ),
            (
                "filters",
                "Filters",
                "Crop, rotate, colour, sound",
                ft.Icons.TUNE_ROUNDED,
                theme.ACCENT_PURPLE,
            ),
        ),
    ),
    (
        "Create",
        (
            (
                "extract",
                "Extract",
                "Audio, stills and GIFs",
                ft.Icons.FILE_DOWNLOAD_OUTLINED,
                theme.ACCENT_CYAN,
            ),
            (
                "watermark",
                "Watermark",
                "Overlay an image",
                ft.Icons.BRANDING_WATERMARK,
                theme.ACCENT_PINK,
            ),
            (
                "remux",
                "Remux",
                "Change container, keep quality",
                ft.Icons.SWAP_HORIZ,
                theme.PRIMARY,
            ),
        ),
    ),
    (
        "Inspect",
        (
            (
                "inspector",
                "Details",
                "Streams, metadata, chapters",
                ft.Icons.ANALYTICS_OUTLINED,
                theme.ACCENT_BLUE,
            ),
            ("targets", "Targets", "Every possible output", ft.Icons.ALT_ROUTE, theme.ACCENT_AMBER),
            (
                "advanced",
                "Advanced",
                "Console, catalog, diagnostics",
                ft.Icons.TUNE_ROUNDED,
                theme.ACCENT_RED,
            ),
        ),
    ),
)

_NEEDS_MEDIA = {
    "convert",
    "compress",
    "trim",
    "filters",
    "extract",
    "watermark",
    "remux",
    "inspector",
    "targets",
}
_ACCEPTS = {
    "compress": {"video"},
    "trim": {"video", "audio"},
    "filters": {"video", "audio"},
    "extract": {"video", "audio"},
    "watermark": {"video", "image"},
}


def _tool_tile(controller, key: str, name: str, desc: str, icon, color: str) -> ft.Control:
    page = controller.page
    session = controller.state.media
    ready = key not in _NEEDS_MEDIA or session is not None
    if session is not None and key in _ACCEPTS:
        ready = session.kind in _ACCEPTS[key]
    tint = color if ready else theme.text_faint(page)

    def open_tool(_e=None) -> None:
        if key in _NEEDS_MEDIA and session is None:
            controller.request_media(key)
            return
        if key in _ACCEPTS and session is not None and session.kind not in _ACCEPTS[key]:
            controller.show_snack(f"This tool needs {' or '.join(sorted(_ACCEPTS[key]))} media")
            controller.request_media(key)
            return
        controller.navigate(key)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Container(
                    content=ft.Icon(icon, size=tokens.ICON_LG, color=tint),
                    width=42,
                    height=42,
                    border_radius=tokens.RADIUS_MD,
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, tint),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(
                    name,
                    size=tokens.FONT_MD,
                    weight=ft.FontWeight.W_600,
                    color=theme.text(page),
                ),
                ft.Text(
                    desc,
                    size=tokens.FONT_XXS,
                    color=theme.text_dim(page),
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
            ],
            spacing=tokens.SPACE_SM,
            tight=True,
        ),
        padding=tokens.SPACE_MD,
        col={"xs": 6, "sm": 4, "lg": 3},
        bgcolor=theme.surface_card(page),
        border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
        border_radius=tokens.RADIUS_LG,
        ink=ready,
        on_click=open_tool,
    )


def _source_button(controller, icon, label: str, on_click) -> ft.Control:
    page = controller.page
    return ft.Column(
        controls=[
            ft.Container(
                content=ft.Icon(icon, size=tokens.ICON_MD, color=theme.primary(page)),
                width=46,
                height=46,
                border_radius=23,
                bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
                alignment=ft.Alignment.CENTER,
                ink=True,
                on_click=on_click,
            ),
            ft.Text(label, size=tokens.FONT_XXS, color=theme.text_dim(page)),
        ],
        spacing=4,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        tight=True,
    )


def _import_hero(controller) -> ft.Control:
    page = controller.page

    def source_sheet(_e=None) -> None:
        controller.request_media("inspector")

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Container(
                    content=ft.Icon(
                        ft.Icons.ADD_ROUNDED,
                        size=tokens.ICON_XL,
                        color=theme.primary(page),
                    ),
                    width=64,
                    height=64,
                    border_radius=32,
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(
                    "Bring in a video, audio file or photo",
                    size=tokens.FONT_XXL,
                    weight=ft.FontWeight.W_700,
                    color=theme.text(page),
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Everything is processed by the Rust engine on this device. "
                    "Choose a source and the studio will show you exactly what the engine can do.",
                    size=tokens.FONT_SM,
                    color=theme.text_dim(page),
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.FilledButton(
                    "Choose media",
                    icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                    height=tokens.BUTTON_H,
                    on_click=source_sheet,
                ),
                ft.Row(
                    controls=[
                        _source_button(
                            controller,
                            ft.Icons.PHOTO_CAMERA_ROUNDED,
                            "Camera",
                            lambda _e: _open_camera(controller),
                        ),
                        _source_button(
                            controller,
                            ft.Icons.MIC_ROUNDED,
                            "Mic",
                            lambda _e: _open_mic(controller),
                        ),
                        _source_button(
                            controller,
                            ft.Icons.LINK_ROUNDED,
                            "URL",
                            lambda _e: _open_url(controller),
                        ),
                    ],
                    spacing=tokens.SPACE_XL,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            spacing=tokens.SPACE_MD,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_XL, vertical=tokens.SPACE_2XL),
        border_radius=tokens.RADIUS_XL,
        gradient=theme.hero_gradient(page),
        border=ft.Border.all(tokens.HAIRLINE, ft.Colors.with_opacity(0.16, theme.primary(page))),
    )


def _open_camera(controller) -> None:
    from screens.capture import show_camera

    show_camera(controller, purpose="inspector")


def _open_mic(controller) -> None:
    from screens.capture import show_audio_recorder

    show_audio_recorder(controller, purpose="inspector")


def _open_url(controller) -> None:
    from components.source_sheet import show_url_sheet

    show_url_sheet(controller, "inspector")


def _quick_actions(controller) -> ft.Control:
    page = controller.page
    session = controller.state.media
    if session is None:
        return ft.Container()
    actions: list[tuple[str, str, ft.IconData]] = [
        ("convert", "Convert", ft.Icons.TRANSFORM_ROUNDED),
    ]
    if session.kind == "video":
        actions.extend(
            [
                ("compress", "Compress", ft.Icons.COMPRESS_ROUNDED),
                ("trim", "Trim", ft.Icons.CONTENT_CUT_ROUNDED),
                ("extract", "Extract", ft.Icons.FILE_DOWNLOAD_OUTLINED),
                ("watermark", "Watermark", ft.Icons.BRANDING_WATERMARK),
            ]
        )
    elif session.kind == "audio":
        actions.extend(
            [
                ("trim", "Trim", ft.Icons.CONTENT_CUT_ROUNDED),
                ("filters", "Filters", ft.Icons.TUNE_ROUNDED),
                ("extract", "Extract", ft.Icons.FILE_DOWNLOAD_OUTLINED),
            ]
        )
    else:
        actions.append(("filters", "Filters", ft.Icons.TUNE_ROUNDED))
    actions.append(("inspector", "Details", ft.Icons.ANALYTICS_OUTLINED))
    return ft.Row(
        controls=[
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(icon, size=tokens.ICON_MD, color=theme.primary(page)),
                        ft.Text(
                            label,
                            size=tokens.FONT_XXS,
                            color=theme.text(page),
                            no_wrap=True,
                        ),
                    ],
                    spacing=4,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    tight=True,
                ),
                padding=ft.Padding.symmetric(horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_SM),
                border_radius=tokens.RADIUS_MD,
                bgcolor=theme.surface_card(page),
                border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
                ink=True,
                on_click=lambda _e, key=key: controller.navigate(key),
            )
            for key, label, icon in actions
        ],
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
    )


def _recent(controller) -> ft.Control:
    page = controller.page
    jobs = [job for job in controller.state.jobs if job.finished][:3]
    if not jobs:
        return ft.Container()
    rows: list[ft.Control] = []
    for job in jobs:
        icon = (
            ft.Icons.CHECK_CIRCLE_ROUNDED if job.status == "completed" else ft.Icons.ERROR_OUTLINE
        )
        color = theme.ok(page) if job.status == "completed" else theme.danger(page)
        rows.append(
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(icon, size=tokens.ICON_MD, color=color),
                        ft.Column(
                            controls=[
                                ft.Text(
                                    Path(job.output_path).name,
                                    size=tokens.FONT_SM,
                                    color=theme.text(page),
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                                ft.Text(
                                    f"{job.title} · {fmt_bytes(job.output_size or 0)}",
                                    size=tokens.FONT_XXS,
                                    color=theme.text_dim(page),
                                ),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                        ft.Icon(
                            ft.Icons.CHEVRON_RIGHT_ROUNDED,
                            size=tokens.ICON_SM,
                            color=theme.text_faint(page),
                        ),
                    ],
                    spacing=tokens.SPACE_MD,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding.symmetric(vertical=tokens.SPACE_SM),
                ink=True,
                on_click=lambda _e, job=job: controller.open_result(job),
            )
        )
    return card(
        page,
        ft.Column(
            controls=[
                section_header(
                    page,
                    "Recent",
                    action=ft.TextButton(
                        "All",
                        on_click=lambda _e: controller.select_tab(1),
                    ),
                ),
                *rows,
            ],
            spacing=0,
        ),
    )


def build_home(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    controls: list[ft.Control] = []
    if st.loading_media:
        controls.append(
            card(
                page,
                ft.Row(
                    controls=[
                        ft.ProgressRing(width=22, height=22, stroke_width=2.5),
                        ft.Text("Reading media…", size=tokens.FONT_SM),
                    ],
                    spacing=tokens.SPACE_MD,
                ),
            )
        )
    if st.engine_error:
        controls.append(
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            "Engine module not loaded",
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_700,
                            color=theme.danger(page),
                        ),
                        ft.Text(
                            st.engine_error,
                            size=tokens.FONT_XXS,
                            color=theme.text_dim(page),
                            selectable=True,
                        ),
                    ],
                    spacing=tokens.SPACE_XS,
                ),
            )
        )
    if st.error:
        controls.append(
            card(
                page,
                ft.Text(
                    st.error,
                    size=tokens.FONT_SM,
                    color=theme.danger(page),
                    selectable=True,
                ),
            )
        )

    session = st.media
    if session is None:
        controls.append(_import_hero(controller))
    else:
        controls.append(
            media_ui.media_hero(
                page,
                session,
                height=220,
                on_preview=lambda _e: _preview(controller),
                on_change=lambda: controller.request_media("inspector"),
            )
        )
        controls.append(_quick_actions(controller))

    controls.append(
        section_header(
            page,
            "Studio",
            "Choose a tool. Unavailable options ask for the right kind of media.",
        )
    )
    for group, tools in _TOOL_GROUPS:
        controls.append(
            ft.Text(
                group.upper(),
                size=tokens.FONT_XXS,
                weight=ft.FontWeight.W_700,
                color=theme.text_faint(page),
            )
        )
        controls.append(
            ft.ResponsiveRow(
                controls=[_tool_tile(controller, *tool) for tool in tools],
                spacing=tokens.SPACE_MD,
                run_spacing=tokens.SPACE_MD,
            )
        )
    controls.append(_recent(controller))
    return screen(page, controls, bottom_padding=tokens.NAV_BAR_CLEARANCE)


def _preview(controller) -> None:
    controller.open_media_preview()
