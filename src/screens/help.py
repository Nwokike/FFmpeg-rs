"""Searchable Help — getting started, real commands, shortcuts and limits."""

from __future__ import annotations

import platform

import flet as ft

from core import theme, tokens
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    CONTACT_EMAIL,
    GITHUB_RELEASES,
    GITHUB_REPO,
    KIRI_APPS_URL,
    PLAY_STORE,
    PRIVACY_POLICY_URL,
    TERMS_OF_SERVICE_URL,
)
from core.shortcuts import SHORTCUT_DOCS
from screens.license_view import show_licenses


def _kbd(page: ft.Page, text: str) -> ft.Control:
    return ft.Container(
        content=ft.Text(
            text,
            font_family=theme.MONO_FONT,
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_600,
            color=theme.text(page),
        ),
        padding=ft.Padding(tokens.SPACE_XS, 2, tokens.SPACE_XS, 2),
        border_radius=tokens.RADIUS_XS,
        bgcolor=theme.surface_alt(page),
    )


def _row(page: ft.Page, icon: ft.IconData, title: str, what: str) -> ft.Control:
    return ft.Row(
        controls=[
            ft.Icon(icon, size=tokens.ICON_SM, color=theme.primary(page)),
            ft.Column(
                controls=[
                    ft.Text(
                        title,
                        size=tokens.FONT_SM,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    ft.Text(what, size=tokens.FONT_XXS, color=theme.text_dim(page)),
                ],
                spacing=tokens.SPACE_XXS,
                expand=True,
            ),
        ],
        vertical_alignment=ft.CrossAxisAlignment.START,
        spacing=tokens.SPACE_SM,
    )


def _key_row(page: ft.Page, combo: str, what: str) -> ft.Control:
    return ft.Row(
        controls=[
            _kbd(page, combo),
            ft.Text(
                what,
                size=tokens.FONT_XXS,
                color=theme.text_dim(page),
                expand=True,
            ),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=tokens.SPACE_SM,
    )


def _code(controller, command: str) -> ft.Control:
    page = controller.page
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Text(
                    command,
                    font_family=theme.MONO_FONT,
                    size=tokens.FONT_XXS,
                    color=theme.LOG_INK,
                    selectable=True,
                    expand=True,
                ),
                ft.IconButton(
                    ft.Icons.COPY_ROUNDED,
                    icon_size=tokens.ICON_SM,
                    icon_color=theme.text_dim(page),
                    tooltip="Copy command",
                    on_click=lambda _event: page.run_task(controller.copy_text, command),
                ),
            ],
            spacing=tokens.SPACE_XS,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding(tokens.SPACE_SM, tokens.SPACE_XS, tokens.SPACE_XS, tokens.SPACE_XS),
        border_radius=tokens.RADIUS_SM,
        bgcolor=theme.TERMINAL_BG_DARK,
    )


def _link(controller, icon: ft.IconData, title: str, url: str | None = None) -> ft.Control:
    page = controller.page

    def open_url(_event=None) -> None:
        if url:
            page.run_task(controller.launch_url, url)

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(icon, size=tokens.ICON_SM, color=theme.primary(page)),
                ft.Text(title, size=tokens.FONT_SM, color=theme.text(page), expand=True),
                ft.Icon(
                    ft.Icons.OPEN_IN_NEW_ROUNDED,
                    size=tokens.ICON_XS,
                    color=theme.text_dim(page),
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=tokens.SPACE_SM,
        ),
        padding=ft.Padding(tokens.SPACE_SM, tokens.SPACE_XS, tokens.SPACE_SM, tokens.SPACE_XS),
        border_radius=tokens.RADIUS_SM,
        ink=bool(url),
        on_click=open_url if url else None,
    )


def _sections(controller) -> list[tuple[str, str, list[tuple[str, ft.Control]]]]:
    page = controller.page
    return [
        (
            "Getting started",
            "pick inspect convert remux trim filter save share",
            [
                (
                    "choose media file",
                    _row(
                        page,
                        ft.Icons.FOLDER_OPEN_ROUNDED,
                        "1 · Choose media",
                        "Pick a video, audio or image file. The engine probes it on-device.",
                    ),
                ),
                (
                    "inspect streams metadata chapters",
                    _row(
                        page,
                        ft.Icons.ANALYTICS_ROUNDED,
                        "2 · Inspect before you convert",
                        "Inspector shows the container, streams, metadata, chapters and "
                        "every target the engine reports for that file.",
                    ),
                ),
                (
                    "convert remux trim filters tool",
                    _row(
                        page,
                        ft.Icons.TUNE_ROUNDED,
                        "3 · Pick the right tool",
                        "Convert for a new codec or container. Remux for stream copy. Trim "
                        "for a window. Filters for scale, crop, color and audio chains.",
                    ),
                ),
                (
                    "run queue progress cancel background",
                    _row(
                        page,
                        ft.Icons.PLAY_ARROW_ROUNDED,
                        "4 · Run and leave it",
                        "Jobs run one at a time. The notification and foreground service "
                        "keep a job alive when you leave the app.",
                    ),
                ),
                (
                    "save share output cache downloads",
                    _row(
                        page,
                        ft.Icons.SAVE_ALT_ROUNDED,
                        "5 · Save or share",
                        "Outputs are written to the app cache first. Save uses the system "
                        "file picker; Share opens the system share sheet.",
                    ),
                ),
            ],
        ),
        (
            "Console commands",
            "ffmpeg command example syntax input output codec filter map",
            [
                (
                    "command format",
                    _row(
                        page,
                        ft.Icons.TERMINAL_ROUNDED,
                        "One FFmpeg command per cell",
                        "Write the command, press Plan, review the summary, then Run plan. "
                        "The ffmpeg prefix is optional.",
                    ),
                ),
                (
                    "convert h264 aac example",
                    _code(
                        controller,
                        "ffmpeg -i input.mp4 -c:v h264 -c:a aac output.mp4",
                    ),
                ),
                (
                    "stream copy remux example",
                    _code(controller, "ffmpeg -i input.mp4 -c copy output.mkv"),
                ),
                (
                    "trim example ss t",
                    _code(
                        controller,
                        "ffmpeg -i input.mp4 -ss 10 -t 30 -c copy output.mp4",
                    ),
                ),
                (
                    "scale filter example",
                    _code(
                        controller,
                        "ffmpeg -i input.mp4 -vf scale=1280:720 -c:v h264 -c:a aac output.mp4",
                    ),
                ),
                (
                    "audio extract example vn flac",
                    _code(controller, "ffmpeg -i input.mp4 -vn -c:a flac output.flac"),
                ),
                (
                    "image frame example",
                    _code(controller, "ffmpeg -i input.mp4 -frames:v 1 output.png"),
                ),
                (
                    "map streams example",
                    _code(
                        controller,
                        "ffmpeg -i input.mp4 -map 0:v -map 0:a -c copy output.mkv",
                    ),
                ),
                (
                    "unknown flags refused",
                    _row(
                        page,
                        ft.Icons.RULE_ROUNDED,
                        "Only real engine flags are accepted",
                        "Unknown flags are refused with the supported list. This app never "
                        "silently drops an option or pretends an unimplemented feature works.",
                    ),
                ),
            ],
        ),
        (
            "Keyboard shortcuts",
            "f1 ctrl enter tab console help keys",
            [
                (
                    f"{combo} {what}",
                    _key_row(page, combo, what),
                )
                for _title, rows in SHORTCUT_DOCS
                for combo, what in rows
            ],
        ),
        (
            "Background jobs",
            "notification foreground service cancel remux transcode progress",
            [
                (
                    "notification foreground service wakelock",
                    _row(
                        page,
                        ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED,
                        "Minimize without losing the job",
                        "A foreground service and wakelock keep the running job alive. "
                        "The ongoing notification shows status and calls you back to Jobs.",
                    ),
                ),
                (
                    "cancel remux progress transcode",
                    _row(
                        page,
                        ft.Icons.CANCEL_ROUNDED,
                        "Cancel availability",
                        "Remux has real progress and a Cancel action. Transcode has neither "
                        "in engine 0.9.9, so the app shows an indeterminate state and no "
                        "fake cancel button.",
                    ),
                ),
                (
                    "interrupted app closed recovery",
                    _row(
                        page,
                        ft.Icons.RESTORE_ROUNDED,
                        "Jobs cannot resume after a process restart",
                        "If Android kills the process, the job is marked Interrupted in "
                        "Queue with the reason. Run it again when you are ready.",
                    ),
                ),
            ],
        ),
        (
            "Permissions & capture",
            "notification camera microphone storage permission settings",
            [
                (
                    "notification permission alerts",
                    _row(
                        page,
                        ft.Icons.NOTIFICATIONS_ROUNDED,
                        "Notifications",
                        "Job progress and completion alerts use the notification "
                        "permission. Settings opens the system permission screen.",
                    ),
                ),
                (
                    "camera microphone capture permission",
                    _row(
                        page,
                        ft.Icons.MIC_ROUNDED,
                        "Camera and microphone",
                        "Capture asks for camera access immediately, and microphone "
                        "access for video sound or audio recording. Denying the "
                        "microphone records silent video.",
                    ),
                ),
                (
                    "storage SAF file picker permission",
                    _row(
                        page,
                        ft.Icons.FOLDER_OPEN_ROUNDED,
                        "Files",
                        "No broad storage permission is requested. Input uses the "
                        "system picker; Save uses the system file picker; Share uses "
                        "the system share sheet.",
                    ),
                ),
            ],
        ),
        (
            "Engine limits",
            "not supported concat join multi output camera microphone live",
            [
                (
                    "concat join multi output not supported",
                    _row(
                        page,
                        ft.Icons.BLOCK_ROUNDED,
                        "Not in remade-ffmpeg 0.9.9",
                        "No concat/join, multi-output, two-pass target-size compression, "
                        "loudness/EQ, live recording, image-sequence extraction or subtitle "
                        "burn-in. Camera and microphone capture is Flet input acquisition, "
                        "not an engine feature; Compress is single-pass.",
                    ),
                ),
                (
                    "container codecs registry",
                    _row(
                        page,
                        ft.Icons.MEMORY_ROUNDED,
                        "Everything comes from the engine",
                        f"{controller.state.codec_count} codecs and "
                        f"{controller.state.format_count} containers are registered by the "
                        "loaded engine build, not by a hardcoded list.",
                    ),
                ),
                (
                    "armeabi v7a excluded",
                    _row(
                        page,
                        ft.Icons.PHONE_ANDROID_ROUNDED,
                        "Android ABIs",
                        "arm64-v8a and x86_64. armeabi-v7a is excluded because a pinned "
                        "engine dependency needs AtomicU64, which 32-bit ARM does not provide.",
                    ),
                ),
            ],
        ),
        (
            "Files, ads and privacy",
            "storage cache save share consent ads privacy permissions",
            [
                (
                    "cache output save share SAF",
                    _row(
                        page,
                        ft.Icons.FOLDER_ROUNDED,
                        "Where outputs go",
                        "Jobs write to the app cache. Save copies through the system file "
                        "picker; Share sends the file to another app.",
                    ),
                ),
                (
                    "ads consent UMP personalized",
                    _row(
                        page,
                        ft.Icons.SHIELD_OUTLINED,
                        "Ad consent",
                        "Google UMP collects consent before personalized ads. Privacy "
                        "options are available in Settings at any time.",
                    ),
                ),
            ],
        ),
        (
            "Resources",
            "github source releases play store privacy terms licenses contact",
            [
                (
                    "source code",
                    _link(controller, ft.Icons.CODE_ROUNDED, "Source code", GITHUB_REPO),
                ),
                (
                    "releases changelog",
                    _link(controller, ft.Icons.NEW_RELEASES_ROUNDED, "Releases", GITHUB_RELEASES),
                ),
                (
                    "play store listing",
                    _link(controller, ft.Icons.SHOP_ROUNDED, "Play Store listing", PLAY_STORE),
                ),
                (
                    "kiri projects",
                    _link(controller, ft.Icons.APPS_ROUNDED, "More apps from Kiri", KIRI_APPS_URL),
                ),
                (
                    "privacy policy",
                    _link(
                        controller,
                        ft.Icons.PRIVACY_TIP_ROUNDED,
                        "Privacy policy",
                        PRIVACY_POLICY_URL,
                    ),
                ),
                (
                    "terms of service",
                    _link(
                        controller,
                        ft.Icons.DESCRIPTION_ROUNDED,
                        "Terms of service",
                        TERMS_OF_SERVICE_URL,
                    ),
                ),
                (
                    "licenses open source",
                    ft.TextButton(
                        "Open-source licenses",
                        icon=ft.Icons.GAVEL_ROUNDED,
                        on_click=lambda _event: (page.pop_dialog(), show_licenses(page)),
                    ),
                ),
                (
                    "contact developer email",
                    _link(
                        controller,
                        ft.Icons.EMAIL_OUTLINED,
                        f"Contact developer · {CONTACT_EMAIL}",
                        f"mailto:{CONTACT_EMAIL}?subject={APP_NAME}%20{APP_VERSION}",
                    ),
                ),
            ],
        ),
        (
            "About",
            "version build engine python flet",
            [
                (
                    "version build engine",
                    _row(
                        page,
                        ft.Icons.INFO_OUTLINE_ROUNDED,
                        f"{APP_NAME} v{APP_VERSION} · build {APP_BUILD_NUMBER}",
                        f"remade-ffmpeg {controller.state.engine_version} · "
                        f"Python {platform.python_version()} · Flet 1.1.4",
                    ),
                ),
                (
                    "engine self test diagnostics",
                    _row(
                        page,
                        ft.Icons.VERIFIED_ROUNDED,
                        "Engine self-test",
                        "Settings → Engine → Run engine self-test probes the same engine "
                        "this screen is built on.",
                    ),
                ),
            ],
        ),
    ]


def show_help(controller) -> None:
    page = controller.page
    width = max(300, min(tokens.DIALOG_W, (page.width or 420) - 64))
    body = ft.Column(spacing=tokens.SPACE_XS, tight=True, width=width)
    dialog = ft.AlertDialog(
        title=ft.Row(
            controls=[
                ft.Icon(ft.Icons.HELP_OUTLINE_ROUNDED, color=theme.primary(page)),
                ft.Text("Help", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            ],
            spacing=tokens.SPACE_SM,
        ),
        content=ft.Column(
            controls=[body],
            spacing=tokens.SPACE_SM,
            tight=True,
            scroll=ft.ScrollMode.AUTO,
            height=min(tokens.DIALOG_HEIGHT, (page.height or 900) - 180),
            width=width,
        ),
        actions=[ft.TextButton("Close", on_click=lambda _event: page.pop_dialog())],
    )

    sections = _sections(controller)

    def render(query: str) -> None:
        needle = query.strip().lower()

        def matches(text: str) -> bool:
            return not needle or needle in text.lower()

        rows: list[ft.Control] = []
        for title, keywords, items in sections:
            hits = [control for text, control in items if matches(f"{title} {keywords} {text}")]
            if hits:
                rows.append(
                    ft.ExpansionTile(
                        title=ft.Text(
                            title,
                            size=tokens.FONT_SM,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(page),
                        ),
                        expanded=bool(needle),
                        controls=hits,
                    )
                )
        if not rows:
            rows.append(
                ft.Text(
                    "Nothing matches that search.",
                    size=tokens.FONT_SM,
                    color=theme.text_dim(page),
                )
            )
        body.controls = rows
        try:
            dialog.update()
        except Exception:
            pass

    search = ft.TextField(
        hint_text="Search help — commands, flags, shortcuts…",
        dense=True,
        text_size=tokens.FONT_SM,
        border=ft.OutlineInputBorder(
            border_radius=tokens.RADIUS_SM,
            side=ft.BorderSide(tokens.HAIRLINE, theme.border(page)),
        ),
        prefix_icon=ft.Icons.SEARCH_ROUNDED,
        on_change=lambda event: render(event.control.value or ""),
    )
    dialog.content.controls.insert(0, search)
    render("")
    page.show_dialog(dialog)
