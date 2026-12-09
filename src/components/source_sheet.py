"""One source chooser for every media action."""

from __future__ import annotations

import flet as ft

from components.ui import card, divider
from core import theme, tokens

_VIDEO_TOOLS = {"compress", "trim", "filters", "extract", "watermark"}
_AUDIO_TOOLS = {"trim", "filters", "extract", "convert", "inspector", "remux", "targets"}


def _close(page: ft.Page) -> None:
    try:
        page.pop_dialog()
    except Exception:
        pass


def _camera_available(page: ft.Page) -> bool:
    try:
        return page.web or page.platform in (
            ft.PagePlatform.ANDROID,
            ft.PagePlatform.ANDROID_TV,
        )
    except Exception:
        return False


def _option(
    page: ft.Page,
    *,
    icon: ft.IconData,
    title: str,
    subtitle: str,
    color: str,
    on_click,
    disabled: bool = False,
) -> ft.Control:
    tint = color if not disabled else theme.text_dim(page)
    return card(
        page,
        ft.Row(
            controls=[
                ft.Container(
                    content=ft.Icon(icon, size=tokens.ICON_LG, color=tint),
                    width=46,
                    height=46,
                    border_radius=tokens.RADIUS_MD,
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, tint),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(page) if not disabled else theme.text_dim(page),
                        ),
                        ft.Text(
                            subtitle,
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                            max_lines=2,
                        ),
                    ],
                    spacing=1,
                    expand=True,
                ),
                ft.Icon(
                    ft.Icons.CHEVRON_RIGHT_ROUNDED,
                    size=tokens.ICON_MD,
                    color=theme.text_faint(page),
                ),
            ],
            spacing=tokens.SPACE_MD,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        on_click=None if disabled else on_click,
        padding=tokens.SPACE_MD,
    )


def show_source_sheet(controller, purpose: str = "inspector") -> None:
    page = controller.page
    purpose = purpose or "inspector"
    wants_video = purpose in _VIDEO_TOOLS or purpose in {
        "convert",
        "inspector",
        "remux",
        "targets",
    }
    wants_audio = purpose in _AUDIO_TOOLS or purpose in {
        "inspector",
        "convert",
        "remux",
        "targets",
    }
    video_only = purpose in {"compress", "watermark"}

    def pick_files(_event=None) -> None:
        _close(page)
        page.run_task(_pick_files, controller, purpose)

    def pick_camera(_event=None) -> None:
        _close(page)
        from screens.capture import show_camera

        show_camera(controller, purpose=purpose)

    def pick_mic(_event=None) -> None:
        _close(page)
        from screens.capture import show_audio_recorder

        show_audio_recorder(controller, purpose=purpose)

    def pick_url(_event=None) -> None:
        _close(page)
        show_url_sheet(controller, purpose)

    camera = _camera_available(page) and (wants_video or not video_only)
    mic = wants_audio
    options: list[ft.Control] = [
        _option(
            page,
            icon=ft.Icons.FOLDER_OPEN_ROUNDED,
            title="Files & gallery",
            subtitle="Pick a video, audio file or photo from this device",
            color=theme.primary(page),
            on_click=pick_files,
        )
    ]
    if camera:
        options.append(
            _option(
                page,
                icon=ft.Icons.PHOTO_CAMERA_ROUNDED,
                title="Camera",
                subtitle="Photo or video with sound, then review before using"
                if not video_only
                else "Record a video, then review before using",
                color=theme.ACCENT_RED,
                on_click=pick_camera,
            )
        )
    if mic:
        options.append(
            _option(
                page,
                icon=ft.Icons.MIC_ROUNDED,
                title="Microphone",
                subtitle="Record a voice note or a new audio source",
                color=theme.ACCENT_AMBER,
                on_click=pick_mic,
            )
        )
    options.append(
        _option(
            page,
            icon=ft.Icons.LINK_ROUNDED,
            title="From a URL",
            subtitle="http(s) or HLS media the engine can open directly",
            color=theme.ACCENT_CYAN,
            on_click=pick_url,
        )
    )

    title = {
        "convert": "Choose a source to convert",
        "compress": "Choose a video to compress",
        "trim": "Choose a clip to trim",
        "filters": "Choose media to filter",
        "extract": "Choose media to extract from",
        "remux": "Choose media to remux",
        "watermark": "Choose media for the watermark",
        "inspector": "Choose media to inspect",
    }.get(purpose, "Choose a source")

    content = ft.Column(
        controls=[
            ft.Text(
                title,
                size=tokens.FONT_XL,
                weight=ft.FontWeight.W_700,
                color=theme.text(page),
            ),
            ft.Text(
                "The file is read by the engine on this device. Nothing is uploaded.",
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
            ft.Container(height=tokens.SPACE_XS),
            *options,
            divider(page, vertical_padding=tokens.SPACE_SM),
            ft.TextButton(
                "Cancel",
                on_click=lambda _e: _close(page),
            ),
        ],
        spacing=tokens.SPACE_SM,
        tight=True,
        scroll=ft.ScrollMode.AUTO,
    )

    if (page.width or 400) >= 640:
        page.show_dialog(
            ft.AlertDialog(
                title=None,
                content=ft.Container(content=content, width=520),
                actions=[],
                modal=False,
            )
        )
    else:
        page.show_dialog(
            ft.BottomSheet(
                content=ft.Container(
                    content=content,
                    padding=ft.Padding.only(
                        left=tokens.SPACE_LG,
                        right=tokens.SPACE_LG,
                        top=tokens.SPACE_LG,
                        bottom=tokens.SPACE_XL,
                    ),
                ),
                show_drag_handle=True,
                use_safe_area=True,
                scrollable=True,
            )
        )


def show_url_sheet(controller, purpose: str) -> None:
    page = controller.page
    url = ft.TextField(
        label="Media URL",
        hint_text="https://example.com/video.mp4 or .m3u8",
        autofocus=True,
        border=ft.OutlineInputBorder(border_radius=tokens.RADIUS_MD),
        keyboard_type=ft.KeyboardType.URL,
    )
    error = ft.Text("", size=tokens.FONT_XS, color=theme.danger(page))

    def go(_event=None) -> None:
        value = (url.value or "").strip()
        if not value.lower().startswith(("http://", "https://")):
            error.value = "Enter an http:// or https:// URL"
            page.update()
            return
        _close(page)
        page.run_task(controller.adopt_media, value, "url", purpose)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("Open from URL", size=tokens.FONT_XL, weight=ft.FontWeight.W_700),
            content=ft.Column(
                controls=[
                    ft.Text(
                        "The engine reads the URL directly. Live HLS streams may not "
                        "declare a duration.",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                    url,
                    error,
                ],
                spacing=tokens.SPACE_SM,
                tight=True,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _e: _close(page)),
                ft.FilledButton("Open", icon=ft.Icons.ARROW_FORWARD_ROUNDED, on_click=go),
            ],
        )
    )


async def _pick_files(controller, purpose: str) -> None:
    path = await controller.media.pick_file()
    if path:
        await controller.adopt_media(path, "file", purpose)
    elif getattr(controller.page, "web", False):
        controller.show_snack("The web preview cannot open local files; use From a URL")
