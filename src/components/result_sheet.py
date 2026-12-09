"""Result sheet: preview, size comparison and export actions."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.media_preview import stop_video_safely, video_uri
from components.ui import divider, fmt_bytes, kv
from core import theme, tokens

_IMAGE = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".jxl", ".bmp", ".tif", ".tiff"}
_VIDEO = {".mp4", ".m4v", ".mkv", ".mov", ".webm", ".avi", ".ts", ".flv", ".ogv"}
_AUDIO = {".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus", ".oga", ".aiff", ".caf"}


def _savings(job) -> str:
    if not job.input_size or not job.output_size:
        return ""
    delta = job.input_size - job.output_size
    pct = delta / job.input_size * 100
    if delta >= 0:
        return f"{pct:.0f}% smaller"
    return f"{abs(pct):.0f}% larger"


def show_result(controller, job) -> None:
    page = controller.page
    path = Path(job.output_path)
    cleanup: list = []
    preview: ft.Control

    if job.status != "completed":
        preview = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.ERROR_OUTLINE, size=44, color=theme.danger(page)),
                    ft.Text(
                        job.error or "This job did not finish.",
                        size=tokens.FONT_SM,
                        color=theme.text_dim(page),
                        selectable=True,
                    ),
                ],
                spacing=tokens.SPACE_SM,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=tokens.SPACE_XL,
            alignment=ft.Alignment.CENTER,
        )
    elif not path.is_file():
        preview = ft.Text(
            "The output file is no longer in app storage.",
            size=tokens.FONT_SM,
            color=theme.warn(page),
        )
    else:
        suffix = path.suffix.lower()
        if suffix in _IMAGE:
            try:
                preview = ft.Container(
                    content=ft.InteractiveViewer(
                        content=ft.Image(src=path.read_bytes(), fit=ft.BoxFit.CONTAIN),
                        min_scale=0.5,
                        max_scale=8,
                        pan_enabled=True,
                        scale_enabled=True,
                    ),
                    height=340,
                    border_radius=tokens.RADIUS_LG,
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                )
            except OSError:
                preview = ft.Text("The image could not be opened.")
        elif suffix in _VIDEO:
            try:
                from flet_video import Video, VideoMedia
            except ImportError:
                preview = ft.Text("Video preview is not installed in this build.")
            else:
                video = Video(
                    playlist=[VideoMedia(video_uri(str(path)))],
                    autoplay=False,
                    fit=ft.BoxFit.CONTAIN,
                )
                cleanup.append(lambda: page.run_task(stop_video_safely, video))
                preview = ft.Container(
                    content=video,
                    height=340,
                    border_radius=tokens.RADIUS_LG,
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    bgcolor=ft.Colors.BLACK,
                )
        elif suffix in _AUDIO:
            try:
                from flet_audio import Audio
            except ImportError:
                preview = ft.Text("Audio preview is not installed in this build.")
            else:
                if path.stat().st_size > 96 * 1024 * 1024:
                    preview = ft.Text("This audio file is too large for inline preview.")
                else:
                    audio = Audio(src=path.read_bytes())
                    status = ft.Text("Ready", size=tokens.FONT_XXS, color=theme.text_dim(page))

                    def play(_e=None):
                        status.value = "Playing…"
                        page.update()
                        page.run_task(audio.play)

                    def pause(_e=None):
                        status.value = "Paused"
                        page.update()
                        page.run_task(audio.pause)

                    async def release():
                        try:
                            await audio.release()
                        except Exception:
                            pass
                        finally:
                            for item in tuple(page.services):
                                if item is audio:
                                    page.services.remove(item)
                                    break

                    cleanup.append(lambda: page.run_task(release))
                    preview = ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Icon(
                                    ft.Icons.GRAPHIC_EQ_ROUNDED,
                                    size=48,
                                    color=theme.primary(page),
                                ),
                                ft.Text(path.name, size=tokens.FONT_SM, color=theme.text(page)),
                                status,
                                ft.Row(
                                    controls=[
                                        ft.FilledButton(
                                            "Play",
                                            icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                            on_click=play,
                                        ),
                                        ft.OutlinedButton(
                                            "Pause",
                                            icon=ft.Icons.PAUSE_ROUNDED,
                                            on_click=pause,
                                        ),
                                    ],
                                    spacing=tokens.SPACE_SM,
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                            ],
                            spacing=tokens.SPACE_SM,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=tokens.SPACE_XL,
                        border_radius=tokens.RADIUS_LG,
                        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
                    )
        else:
            preview = ft.Text(
                "Preview is not available for this format. Save or share it to open it elsewhere.",
                size=tokens.FONT_SM,
                color=theme.text_dim(page),
            )

    facts: list[ft.Control] = []
    if job.input_size:
        facts.append(kv(page, "Original", fmt_bytes(job.input_size)))
    if job.output_size:
        facts.append(kv(page, "Output", fmt_bytes(job.output_size)))
    saving = _savings(job)
    if saving:
        facts.append(kv(page, "Change", saving))
    if job.warnings:
        facts.append(
            ft.Text(
                " · ".join(job.warnings[:4]),
                size=tokens.FONT_XXS,
                color=theme.warn(page),
            )
        )

    def close(_event=None) -> None:
        for action in cleanup:
            action()
        try:
            page.pop_dialog()
        except Exception:
            pass

    def done(_event=None) -> None:
        close()
        page.run_task(controller.ads.show_interstitial, allow_fresh=True)

    actions: list[ft.Control] = []
    if path.is_file():
        actions.extend(
            [
                ft.FilledButton(
                    "Save",
                    icon=ft.Icons.SAVE_ALT_ROUNDED,
                    on_click=lambda _e: page.run_task(controller.save_job, job),
                ),
                ft.TextButton(
                    "Share",
                    icon=ft.Icons.SHARE_ROUNDED,
                    on_click=lambda _e: page.run_task(controller.share_job, job),
                ),
                ft.TextButton(
                    "Open",
                    icon=ft.Icons.OPEN_IN_NEW_ROUNDED,
                    on_click=lambda _e: page.run_task(controller.open_job_file, job),
                ),
            ]
        )
        if job.op == "remux":
            actions.append(
                ft.TextButton(
                    "Retry",
                    icon=ft.Icons.REFRESH_ROUNDED,
                    on_click=lambda _e: (close(), controller.retry_job(job)),
                )
            )
    actions.append(ft.TextButton("Done", on_click=done))

    content = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(
                                path.name or job.title,
                                size=tokens.FONT_XL,
                                weight=ft.FontWeight.W_700,
                                color=theme.text(page),
                                max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                f"{job.title} · {job.status}",
                                size=tokens.FONT_XS,
                                color=theme.ok(page)
                                if job.status == "completed"
                                else theme.danger(page),
                            ),
                        ],
                        spacing=1,
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.CHECK_ROUNDED
                            if job.status == "completed"
                            else ft.Icons.ERROR_OUTLINE,
                            color=theme.on_primary(page)
                            if job.status == "completed"
                            else ft.Colors.WHITE,
                        ),
                        width=40,
                        height=40,
                        border_radius=20,
                        bgcolor=theme.primary(page)
                        if job.status == "completed"
                        else theme.danger(page),
                        alignment=ft.Alignment.CENTER,
                    ),
                ]
            ),
            preview,
            ft.Column(controls=facts, spacing=tokens.SPACE_XS),
            divider(page),
            ft.Row(controls=actions, wrap=True, spacing=tokens.SPACE_SM),
        ],
        spacing=tokens.SPACE_MD,
        tight=True,
        scroll=ft.ScrollMode.AUTO,
    )

    if (page.width or 400) >= 640:
        page.show_dialog(
            ft.AlertDialog(
                content=ft.Container(content=content, width=600, height=620),
                actions=[],
                on_dismiss=lambda _e: [action() for action in cleanup],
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
                scrollable=True,
                on_dismiss=lambda _e: [action() for action in cleanup],
            )
        )
