"""Shared media preview dialog (image, video, audio).

Local files are converted to file:// URIs because flet_video's resource field
is a URI, not a filesystem path. The same helper is used by every tool hero so
the play affordance is never a dead button.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import flet as ft

from core import theme, tokens
from core.media import MediaSession


async def stop_video_safely(video) -> None:
    """Stop a Video player; safe to call after it has been unmounted."""
    try:
        await video.stop()
    except Exception:
        pass


def video_uri(path: str) -> str:
    text = (path or "").strip()
    if text.startswith(("http://", "https://", "file://")):
        return text
    try:
        return Path(text).resolve().as_uri()
    except OSError, ValueError:
        return text


def show_preview(controller) -> None:
    session: MediaSession | None = controller.state.media
    if session is None:
        controller.show_snack("Choose media first")
        return
    page = controller.page
    cleanup: list = []

    if session.kind == "image":
        try:
            body: ft.Control = ft.InteractiveViewer(
                content=ft.Image(
                    src=Path(session.path).read_bytes(),
                    fit=ft.BoxFit.CONTAIN,
                ),
                min_scale=0.5,
                max_scale=8,
                pan_enabled=True,
                scale_enabled=True,
            )
        except OSError:
            body = ft.Text("Could not read the image.")
    elif session.kind == "video":
        try:
            from flet_video import Video, VideoMedia
        except ImportError:
            body = ft.Text("Video preview is not installed in this build.")
        else:

            async def capture_poster() -> None:
                try:
                    await video.seek(ft.Duration(milliseconds=250))
                    await asyncio.sleep(0.45)
                    shot = await video.take_screenshot("image/jpeg")
                except Exception:
                    return
                if shot:
                    session.poster = shot

            video = Video(
                playlist=[VideoMedia(video_uri(session.path))],
                autoplay=True,
                fit=ft.BoxFit.CONTAIN,
                on_load=lambda _e: page.run_task(capture_poster),
                on_error=lambda event: controller.show_snack(
                    f"Video preview failed: {getattr(event, 'data', event)}"
                ),
            )
            cleanup.append(lambda: page.run_task(stop_video_safely, video))
            body = ft.Container(
                content=video,
                height=380,
                border_radius=tokens.RADIUS_LG,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                bgcolor=ft.Colors.BLACK,
            )
    else:
        try:
            from flet_audio import Audio
        except ImportError:
            body = ft.Text("Audio preview is not installed in this build.")
        else:
            try:
                size = Path(session.path).stat().st_size
            except OSError:
                size = 0
            if size > 96 * 1024 * 1024:
                body = ft.Text(
                    "This audio file is too large for inline preview. Save or share it instead."
                )
            else:
                audio = Audio(src=Path(session.path).read_bytes(), autoplay=False)

                async def release() -> None:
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
                body = ft.Column(
                    controls=[
                        ft.Icon(
                            ft.Icons.GRAPHIC_EQ_ROUNDED,
                            size=64,
                            color=theme.primary(page),
                        ),
                        ft.Text(
                            session.name,
                            size=tokens.FONT_MD,
                            color=theme.text(page),
                        ),
                        ft.Row(
                            controls=[
                                ft.FilledButton(
                                    "Play",
                                    icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                    on_click=lambda _e: page.run_task(audio.play),
                                ),
                                ft.OutlinedButton(
                                    "Pause",
                                    icon=ft.Icons.PAUSE_ROUNDED,
                                    on_click=lambda _e: page.run_task(audio.pause),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=tokens.SPACE_SM,
                        ),
                    ],
                    spacing=tokens.SPACE_MD,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                )

    def close(_event=None) -> None:
        for action in cleanup:
            action()
        try:
            page.pop_dialog()
        except Exception:
            pass
        if controller.state.active_view in ("home", "inspector"):
            controller.render()
        else:
            controller.render(light=True)

    page.show_dialog(
        ft.AlertDialog(
            content=ft.Container(content=body, width=620),
            actions=[ft.TextButton("Close", on_click=close)],
            on_dismiss=lambda _e: [action() for action in cleanup],
        )
    )
