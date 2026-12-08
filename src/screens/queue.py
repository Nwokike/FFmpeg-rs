"""Queue and history: serial jobs, honest progress, save/share."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import card, empty, fmt_bytes, section
from core import theme, tokens


def _job_card(controller, job) -> ft.Control:
    page = controller.page
    controls: list[ft.Control] = [
        ft.Row(
            controls=[
                ft.Text(
                    job.op.upper(),
                    size=tokens.FONT_XS,
                    weight=ft.FontWeight.BOLD,
                    color=theme.primary(page),
                ),
                ft.Container(expand=True),
                ft.Text(
                    job.status.capitalize(),
                    size=tokens.FONT_XS,
                    color=theme.warn(page)
                    if job.status in ("failed", "interrupted")
                    else theme.text_dim(page),
                ),
            ]
        ),
        ft.Text(
            Path(job.input_path).name,
            size=tokens.FONT_SM,
            color=theme.text(page),
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
        ft.Text(
            Path(job.output_path).name,
            size=tokens.FONT_XS,
            color=theme.text_dim(page),
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
    ]
    if job.running:
        if job.progress is not None:
            controls.append(ft.ProgressBar(value=job.progress, color=theme.primary(page)))
        else:
            controls.append(
                ft.Text(
                    "Transcode has no progress or cancel in engine 0.9.9",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                )
            )
    if job.finished and job.error:
        controls.append(
            ft.Text(job.error, size=tokens.FONT_XS, color=theme.warn(page), selectable=True)
        )
    controls.extend(
        ft.Text(warning, size=tokens.FONT_XS, color=theme.warn(page)) for warning in job.warnings
    )
    if job.status == "completed":
        controls.append(
            ft.Text(fmt_bytes(job.output_size), size=tokens.FONT_XS, color=theme.text_dim(page))
        )
        controls.append(
            ft.Row(
                controls=[
                    ft.FilledButton(
                        "Save",
                        icon=ft.Icons.SAVE_ALT_ROUNDED,
                        on_click=lambda _e: page.run_task(controller.save_job, job),
                    ),
                    ft.TextButton(
                        "Preview",
                        icon=ft.Icons.VISIBILITY_OUTLINED,
                        on_click=lambda _e: _preview(controller, job),
                    ),
                    ft.TextButton(
                        "Share",
                        icon=ft.Icons.SHARE_ROUNDED,
                        on_click=lambda _e: page.run_task(controller.share_job, job),
                    ),
                ],
                spacing=tokens.SPACE_SM,
            )
        )
    if job.cancellable:
        controls.append(
            ft.TextButton(
                "Cancel",
                icon=ft.Icons.CLOSE_ROUNDED,
                on_click=lambda _e: controller.cancel_job(job.id),
            )
        )
    return card(page, ft.Column(controls=controls, spacing=tokens.SPACE_XS))


_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
_VIDEO_SUFFIXES = {
    ".mp4",
    ".m4v",
    ".mov",
    ".mkv",
    ".webm",
    ".avi",
    ".ts",
    ".m2ts",
    ".flv",
    ".ogv",
}
_AUDIO_SUFFIXES = {
    ".mp3",
    ".m4a",
    ".aac",
    ".wav",
    ".flac",
    ".ogg",
    ".opus",
    ".oga",
    ".aif",
    ".aiff",
}


def _fact(page: ft.Page, label: str, value: str) -> ft.Control:
    return ft.Row(
        controls=[
            ft.Text(label, size=tokens.FONT_XS, color=theme.text_dim(page), width=90),
            ft.Text(value, size=tokens.FONT_XS, color=theme.text(page), expand=True),
        ],
        spacing=tokens.SPACE_SM,
    )


def _video_supported(page: ft.Page) -> bool:
    """flet-video's Linux desktop client is the full flavor with libmpv."""
    try:
        return page.web or page.platform != ft.PagePlatform.LINUX
    except Exception:
        return True


def _preview(controller, job) -> None:
    page = controller.page
    path = Path(job.output_path)
    suffix = path.suffix.lower()
    controls: list[ft.Control] = []
    cleanup: list = []

    if not path.exists():
        controls.append(
            ft.Text(
                "The output file is no longer in the app cache.",
                size=tokens.FONT_XS,
                color=theme.warn(page),
            )
        )
    elif suffix in _IMAGE_SUFFIXES:
        controls.append(
            ft.Container(
                content=ft.InteractiveViewer(
                    content=ft.Image(
                        src=path.read_bytes(),
                        fit=ft.BoxFit.CONTAIN,
                        height=280,
                    ),
                    min_scale=0.5,
                    max_scale=6,
                    pan_enabled=True,
                    scale_enabled=True,
                ),
                border_radius=tokens.RADIUS_MD,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            )
        )
    elif suffix in _VIDEO_SUFFIXES and _video_supported(page):
        try:
            from flet_video import Video, VideoMedia
        except ImportError:
            controls.append(_preview_fallback(page))
        else:
            controls.append(
                ft.Container(
                    content=Video(
                        playlist=[VideoMedia(str(path))],
                        autoplay=False,
                        fit=ft.BoxFit.CONTAIN,
                        on_error=lambda event: controller.show_snack(
                            f"Preview failed: {getattr(event, 'data', event)}"
                        ),
                    ),
                    height=280,
                    border_radius=tokens.RADIUS_MD,
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    bgcolor=theme.BLACK,
                )
            )
    elif suffix in _AUDIO_SUFFIXES:
        try:
            from flet_audio import Audio
        except ImportError:
            controls.append(_preview_fallback(page))
        else:
            # flet-audio resolves string sources as app assets/URLs on mobile;
            # bytes are the reliable path for a cache file.
            if path.stat().st_size > 64 * 1024 * 1024:
                controls.append(
                    ft.Text(
                        "This audio file is too large for inline preview; use Share to open it.",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    )
                )
                audio = None
            else:
                audio = Audio(src=path.read_bytes(), autoplay=False)
            if audio is not None and audio not in page.services:
                page.services.append(audio)
            audio_status = ft.Text(
                "Ready to play",
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            )

            async def play_audio_task() -> None:
                try:
                    await audio.play()
                except Exception as exc:
                    controller.show_snack(f"Audio preview failed: {exc}")

            def play_audio(_event=None) -> None:
                audio_status.value = "Playing…"
                page.update()
                page.run_task(play_audio_task)

            def pause_audio(_event=None) -> None:
                audio_status.value = "Paused"
                page.update()
                page.run_task(audio.pause)

            async def stop_audio_task() -> None:
                try:
                    await audio.pause()
                    await audio.seek(0)
                except Exception:
                    pass

            def stop_audio(_event=None) -> None:
                audio_status.value = "Stopped"
                page.update()
                page.run_task(stop_audio_task)

            async def release_audio() -> None:
                try:
                    await audio.release()
                except Exception:
                    pass
                try:
                    page.services.remove(audio)
                except ValueError:
                    pass

            if audio is not None:
                cleanup.append(lambda: page.run_task(release_audio))
                controls.append(
                    card(
                        page,
                        ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Icon(
                                            ft.Icons.AUDIOTRACK_ROUNDED,
                                            color=theme.primary(page),
                                        ),
                                        ft.Column(
                                            controls=[
                                                ft.Text(
                                                    path.name,
                                                    size=tokens.FONT_SM,
                                                    color=theme.text(page),
                                                    weight=ft.FontWeight.W_600,
                                                ),
                                                audio_status,
                                            ],
                                            spacing=0,
                                            expand=True,
                                        ),
                                    ],
                                    spacing=tokens.SPACE_SM,
                                ),
                                ft.Row(
                                    controls=[
                                        ft.FilledButton(
                                            "Play",
                                            icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                            on_click=play_audio,
                                        ),
                                        ft.OutlinedButton(
                                            "Pause",
                                            icon=ft.Icons.PAUSE_ROUNDED,
                                            on_click=pause_audio,
                                        ),
                                        ft.TextButton(
                                            "Stop",
                                            icon=ft.Icons.STOP_ROUNDED,
                                            on_click=stop_audio,
                                        ),
                                    ],
                                    spacing=tokens.SPACE_SM,
                                    wrap=True,
                                ),
                            ],
                            spacing=tokens.SPACE_SM,
                        ),
                        padding=tokens.SPACE_MD,
                    )
                )
    else:
        controls.append(_preview_fallback(page))

    controls.extend(
        [
            _fact(page, "Operation", job.op),
            _fact(page, "File", path.name),
            _fact(page, "Size", fmt_bytes(job.output_size)),
            _fact(page, "Status", job.status),
            ft.Text(
                job.output_path,
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
                selectable=True,
            ),
        ]
    )
    actions: list[ft.Control] = []
    if path.exists():
        actions.extend(
            [
                ft.FilledButton(
                    "Save",
                    icon=ft.Icons.SAVE_ALT_ROUNDED,
                    on_click=lambda _event: page.run_task(controller.save_job, job),
                ),
                ft.TextButton(
                    "Share",
                    icon=ft.Icons.SHARE_ROUNDED,
                    on_click=lambda _event: page.run_task(controller.share_job, job),
                ),
            ]
        )
    actions.append(
        ft.TextButton(
            "Copy path",
            icon=ft.Icons.COPY_ROUNDED,
            on_click=lambda _event: page.run_task(controller.copy_text, job.output_path),
        )
    )

    def close_preview(_event=None) -> None:
        for item in cleanup:
            item()
        page.pop_dialog()

    actions.append(ft.TextButton("Close", on_click=close_preview))
    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                path.name or "Output preview",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
                color=theme.text(page),
            ),
            content=ft.Column(controls=controls, spacing=tokens.SPACE_SM, tight=True),
            actions=actions,
            scrollable=True,
            on_dismiss=lambda _event: [item() for item in cleanup],
        )
    )


def _preview_fallback(page: ft.Page) -> ft.Control:
    return ft.Text(
        "Inline playback is unavailable on this platform. Use Save or Share to "
        "open the file in another app.",
        size=tokens.FONT_XS,
        color=theme.text_dim(page),
    )


def build_queue(controller) -> ft.Control:
    page = controller.page
    jobs = controller.state.jobs
    if not jobs:
        return empty(
            page,
            "Queue is empty",
            "Run a conversion, remux or console command; jobs are serial and stay here.",
        )
    controls: list[ft.Control] = [
        ft.Row(
            controls=[
                section(page, "Serial engine jobs"),
                ft.Container(expand=True),
                ft.TextButton(
                    "Clear finished",
                    on_click=lambda _e: _clear(controller),
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        *[_job_card(controller, job) for job in jobs],
        controller.ads.banner("queue"),
    ]
    return ft.Column(
        controls=controls,
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def _clear(controller) -> None:
    controller.clear_finished()
