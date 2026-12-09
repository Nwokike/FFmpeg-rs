"""Camera and microphone capture with a review step before import."""

from __future__ import annotations

import asyncio
import time
import wave
from pathlib import Path

import flet as ft

from components.media_preview import stop_video_safely, video_uri
from components.ui import card
from core import theme, tokens
from core.storage_paths import captures_dir


def _stamp() -> str:
    return time.strftime("%Y%m%d-%H%M%S")


def _save_bytes(data: bytes, suffix: str) -> Path:
    path = captures_dir() / f"capture-{_stamp()}.{suffix.lstrip('.')}"
    path.write_bytes(data)
    return path


def _camera_available(page: ft.Page) -> bool:
    try:
        return page.web or page.platform in (
            ft.PagePlatform.ANDROID,
            ft.PagePlatform.ANDROID_TV,
        )
    except Exception:
        return False


def show_capture_chooser(controller) -> None:
    from components.source_sheet import show_source_sheet

    show_source_sheet(controller, "inspector")


def show_camera(controller, purpose: str = "inspector") -> None:
    page = controller.page
    try:
        import flet_camera as fc
        import flet_permission_handler as fph
    except ImportError:
        controller.show_snack("Camera support is not installed in this build")
        return
    if not _camera_available(page):
        controller.show_snack("Camera capture is available on Android and the web build")
        return

    camera = fc.Camera(preview_enabled=True)
    state = {"recording": False, "index": 0, "flash": "off", "busy": False}
    cameras: list = []
    status = ft.Text("Starting camera…", size=tokens.FONT_XS, color=theme.text_dim(page))

    permissions = fph.PermissionHandler()
    _ = permissions  # auto-registers; the closure keeps it alive

    photo_button = ft.FilledButton(
        "Take photo",
        icon=ft.Icons.PHOTO_CAMERA_ROUNDED,
        disabled=True,
        on_click=lambda _e: page.run_task(take_photo),
    )
    record_button = ft.OutlinedButton(
        "Record video",
        icon=ft.Icons.FIBER_MANUAL_RECORD_ROUNDED,
        disabled=True,
        on_click=lambda _e: page.run_task(toggle_recording),
    )
    switch_button = ft.IconButton(
        ft.Icons.CAMERA_FRONT_ROUNDED,
        tooltip="Switch camera",
        disabled=True,
        on_click=lambda _e: page.run_task(switch_camera),
    )
    flash_button = ft.IconButton(
        ft.Icons.FLASH_OFF_ROUNDED,
        tooltip="Flash",
        disabled=True,
        on_click=lambda _e: page.run_task(toggle_flash),
    )

    def set_status(text: str, error: bool = False) -> None:
        status.value = text
        status.color = theme.danger(page) if error else theme.text_dim(page)
        try:
            status.update()
        except Exception:
            pass

    def camera_state(event) -> None:
        error = getattr(event, "error_description", None)
        if error:
            set_status(str(error), error=True)

    camera.on_state_change = camera_state

    async def stop_preview() -> None:
        try:
            if state["recording"]:
                await camera.stop_video_recording()
                state["recording"] = False
            await camera.pause_preview()
        except Exception:
            pass

    async def start_camera() -> None:
        try:
            granted = await permissions.request(fph.Permission.CAMERA)
            if granted != fph.PermissionStatus.GRANTED:
                set_status("Camera permission was not granted", error=True)
                return
            microphone = await permissions.request(fph.Permission.MICROPHONE)
            has_microphone = microphone == fph.PermissionStatus.GRANTED
            cameras[:] = await camera.get_available_cameras()
            if not cameras:
                set_status("No camera was found", error=True)
                return
            index = next(
                (
                    i
                    for i, item in enumerate(cameras)
                    if str(getattr(item, "lens_direction", "")).endswith("back")
                ),
                0,
            )
            state["index"] = index
            await camera.initialize(
                cameras[index],
                fc.ResolutionPreset.HIGH,
                enable_audio=has_microphone,
            )
            photo_button.disabled = False
            record_button.disabled = False
            switch_button.disabled = len(cameras) < 2
            flash_button.disabled = False
            set_status(
                "Camera ready"
                if has_microphone
                else "Camera ready · video will record without sound"
            )
            page.update()
        except Exception as exc:
            set_status(f"Camera could not start: {exc}", error=True)

    async def take_photo() -> None:
        if state["busy"]:
            return
        state["busy"] = True
        try:
            set_status("Taking photo…")
            data = await camera.take_picture()
            path = _save_bytes(data, "jpg")
        except Exception as exc:
            set_status(f"Photo failed: {exc}", error=True)
            return
        finally:
            state["busy"] = False
        await stop_preview()
        _close(page)
        _review_capture(controller, str(path), "image", purpose, retake=show_camera)

    async def toggle_recording() -> None:
        if state["busy"]:
            return
        state["busy"] = True
        try:
            if not state["recording"]:
                await camera.prepare_for_video_recording()
                await camera.start_video_recording()
                state["recording"] = True
                record_button.text = "Stop recording"
                record_button.icon = ft.Icons.STOP_CIRCLE_ROUNDED
                set_status("Recording video…")
                page.update()
                return
            data = await camera.stop_video_recording()
            state["recording"] = False
            suffix = fc.detect_video_extension(data) or "mp4"
            if suffix == "bin":
                suffix = "mp4"
            path = _save_bytes(data, suffix)
        except Exception as exc:
            set_status(f"Recording failed: {exc}", error=True)
            state["recording"] = False
            return
        finally:
            state["busy"] = False
        await stop_preview()
        _close(page)
        _review_capture(controller, str(path), "video", purpose, retake=show_camera)

    async def switch_camera() -> None:
        if len(cameras) < 2 or state["recording"]:
            return
        state["index"] = (state["index"] + 1) % len(cameras)
        try:
            await camera.set_description(cameras[state["index"]])
            set_status("Camera switched")
        except Exception as exc:
            set_status(f"Switch failed: {exc}", error=True)

    async def toggle_flash() -> None:
        if state["recording"]:
            return
        state["flash"] = "torch" if state["flash"] == "off" else "off"
        try:
            await camera.set_flash_mode(
                fc.FlashMode.TORCH if state["flash"] == "torch" else fc.FlashMode.OFF
            )
            flash_button.icon = (
                ft.Icons.FLASH_ON_ROUNDED
                if state["flash"] == "torch"
                else ft.Icons.FLASH_OFF_ROUNDED
            )
            page.update()
        except Exception as exc:
            set_status(f"Flash unavailable: {exc}", error=True)

    def close(_event=None) -> None:
        page.run_task(stop_preview)
        _close(page)

    page.show_dialog(
        ft.AlertDialog(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=camera,
                        height=320,
                        border_radius=tokens.RADIUS_LG,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        bgcolor=ft.Colors.BLACK,
                    ),
                    status,
                    ft.Row(
                        controls=[photo_button, record_button, switch_button, flash_button],
                        wrap=True,
                        spacing=tokens.SPACE_SM,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                ],
                spacing=tokens.SPACE_SM,
                tight=True,
            ),
            actions=[ft.TextButton("Close", on_click=close)],
            on_dismiss=lambda _e: page.run_task(stop_preview),
        )
    )
    page.run_task(start_camera)


def show_audio_recorder(controller, purpose: str = "inspector") -> None:
    page = controller.page
    try:
        import flet_audio_recorder as far
    except ImportError:
        controller.show_snack("Microphone recording is not installed in this build")
        return

    sample_rate = 48000
    channels = 2
    configuration = far.AudioRecorderConfiguration(
        # PCM16 streaming avoids the desktop plugin's ffmpeg-based WAV encoder
        # (which fails when ffmpeg is not installed) and gives web/mobile the
        # exact same path: collect chunks, then write the WAV header ourselves.
        encoder=far.AudioEncoder.PCM16BITS,
        channels=channels,
        sample_rate=sample_rate,
    )
    chunks: dict[int, bytes] = {}
    output = captures_dir() / f"microphone-{_stamp()}.wav"
    state = {"recording": False, "paused": False, "started": 0.0, "accum": 0.0}
    status = ft.Text("Ready to record.", size=tokens.FONT_XS, color=theme.text_dim(page))
    elapsed = ft.Text("00:00", size=tokens.FONT_XXL, weight=ft.FontWeight.W_700)

    def on_stream(event) -> None:
        try:
            chunks[int(event.sequence)] = bytes(event.chunk)
        except Exception:
            return

    # Pass the handler in the constructor: AudioRecorder is a Service and
    # registers itself before an attribute assigned afterwards could reach the
    # client.
    recorder = far.AudioRecorder(configuration=configuration, on_stream=on_stream)

    start_button = ft.FilledButton(
        "Start recording",
        icon=ft.Icons.MIC_ROUNDED,
        on_click=lambda _e: page.run_task(start_recording),
    )
    pause_button = ft.OutlinedButton(
        "Pause",
        icon=ft.Icons.PAUSE_ROUNDED,
        visible=False,
        on_click=lambda _e: page.run_task(toggle_pause),
    )
    stop_button = ft.OutlinedButton(
        "Stop & review",
        icon=ft.Icons.STOP_CIRCLE_ROUNDED,
        visible=False,
        on_click=lambda _e: page.run_task(stop_recording),
    )

    def set_status(text: str, error: bool = False) -> None:
        status.value = text
        status.color = theme.danger(page) if error else theme.text_dim(page)
        try:
            status.update()
        except Exception:
            pass

    async def tick() -> None:
        while state["recording"]:
            if not state["paused"]:
                total = state["accum"] + (time.monotonic() - state["started"])
                seconds = int(total)
                elapsed.value = f"{seconds // 60:02d}:{seconds % 60:02d}"
                try:
                    elapsed.update()
                except Exception:
                    pass
            await asyncio.sleep(1)

    async def start_recording() -> None:
        chunks.clear()
        try:
            if not await recorder.has_permission():
                set_status("Microphone permission was not granted", error=True)
                return
            started = await recorder.start_recording(configuration=configuration)
            if not started:
                set_status("The recorder did not start", error=True)
                return
        except Exception as exc:
            set_status(f"Recording failed: {exc}", error=True)
            return
        state.update(recording=True, paused=False, started=time.monotonic(), accum=0.0)
        start_button.visible = False
        pause_button.visible = True
        stop_button.visible = True
        set_status("Recording…")
        page.update()
        page.run_task(tick)

    async def toggle_pause() -> None:
        if not state["recording"]:
            return
        try:
            if state["paused"]:
                await recorder.resume_recording()
                state["started"] = time.monotonic()
                state["paused"] = False
                pause_button.text = "Pause"
                set_status("Recording…")
            else:
                await recorder.pause_recording()
                state["accum"] += time.monotonic() - state["started"]
                state["paused"] = True
                pause_button.text = "Resume"
                set_status("Paused")
        except Exception as exc:
            set_status(f"Pause failed: {exc}", error=True)
            return
        page.update()

    def write_wav() -> Path | None:
        data = b"".join(chunks[index] for index in sorted(chunks))
        if not data:
            return None
        try:
            with wave.open(str(output), "wb") as handle:
                handle.setnchannels(channels)
                handle.setsampwidth(2)
                handle.setframerate(sample_rate)
                handle.writeframes(data)
        except OSError:
            return None
        return output

    async def stop_recording() -> None:
        try:
            await recorder.stop_recording()
        except Exception as exc:
            set_status(f"Could not stop: {exc}", error=True)
            return
        state["recording"] = False
        state["paused"] = False
        # Let the final PCM chunk reach the event loop before writing the header.
        await asyncio.sleep(0.15)
        saved = write_wav()
        _close(page)
        if saved is not None and saved.is_file():
            _review_capture(controller, str(saved), "audio", purpose, retake=show_audio_recorder)
        else:
            controller.show_snack("No audio was captured")

    def close(_event=None) -> None:
        async def discard() -> None:
            if state["recording"]:
                try:
                    await recorder.cancel_recording()
                except Exception:
                    pass

        page.run_task(discard)
        _close(page)

    page.show_dialog(
        ft.AlertDialog(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Record audio",
                        size=tokens.FONT_XL,
                        weight=ft.FontWeight.W_700,
                        color=theme.text(page),
                    ),
                    ft.Text(
                        "Records 48 kHz stereo PCM and writes a WAV locally, then lets "
                        "you review it before import.",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Icon(
                                    ft.Icons.MIC_ROUNDED,
                                    size=48,
                                    color=theme.primary(page),
                                ),
                                elapsed,
                                status,
                            ],
                            spacing=tokens.SPACE_SM,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=tokens.SPACE_XL,
                        border_radius=tokens.RADIUS_LG,
                        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Row(
                        controls=[start_button, pause_button, stop_button],
                        spacing=tokens.SPACE_SM,
                        wrap=True,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                ],
                spacing=tokens.SPACE_MD,
                tight=True,
            ),
            actions=[ft.TextButton("Close", on_click=close)],
            on_dismiss=lambda _e: page.run_task(_noop),
        )
    )


async def _noop() -> None:
    return None


def _close(page: ft.Page) -> None:
    try:
        page.pop_dialog()
    except Exception:
        pass


def _review_capture(
    controller,
    path: str,
    kind: str,
    purpose: str,
    *,
    retake,
) -> None:
    page = controller.page
    preview: ft.Control
    cleanup: list = []
    if kind == "image":
        try:
            preview = ft.Container(
                content=ft.InteractiveViewer(
                    content=ft.Image(src=Path(path).read_bytes(), fit=ft.BoxFit.CONTAIN),
                    min_scale=0.5,
                    max_scale=6,
                    pan_enabled=True,
                    scale_enabled=True,
                ),
                height=320,
                border_radius=tokens.RADIUS_LG,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            )
        except OSError:
            preview = ft.Text("The capture file could not be read.")
    elif kind == "video":
        try:
            from flet_video import Video, VideoMedia
        except ImportError:
            preview = ft.Text("Video preview is not installed in this build.")
        else:
            video = Video(
                playlist=[VideoMedia(video_uri(str(Path(path))))],
                autoplay=False,
                fit=ft.BoxFit.CONTAIN,
            )
            preview = ft.Container(
                content=video,
                height=320,
                border_radius=tokens.RADIUS_LG,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                bgcolor=ft.Colors.BLACK,
            )
            cleanup.append(lambda: page.run_task(stop_video_safely, video))
    else:
        try:
            from flet_audio import Audio
        except ImportError:
            preview = ft.Text("Audio preview is not installed in this build.")
        else:
            if Path(path).stat().st_size > 96 * 1024 * 1024:
                preview = ft.Text(
                    "This recording is too large for inline preview. Save or share it instead."
                )
            else:
                audio = Audio(src=Path(path).read_bytes())
                preview = card(
                    page,
                    ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.GRAPHIC_EQ_ROUNDED,
                                size=48,
                                color=theme.primary(page),
                            ),
                            ft.Text(
                                Path(path).name,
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
                        spacing=tokens.SPACE_SM,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                )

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

    def discard(_event=None) -> None:
        for action in cleanup:
            action()
        _close(page)
        retake(controller, purpose)

    def use(_event=None) -> None:
        for action in cleanup:
            action()
        _close(page)
        page.run_task(controller.adopt_media, path, "capture", purpose)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("Review capture", size=tokens.FONT_XL, weight=ft.FontWeight.W_700),
            content=ft.Column(controls=[preview], spacing=tokens.SPACE_SM, tight=True),
            actions=[
                ft.TextButton("Retake", icon=ft.Icons.REPLAY_ROUNDED, on_click=discard),
                ft.FilledButton("Use this", icon=ft.Icons.CHECK_ROUNDED, on_click=use),
            ],
            on_dismiss=lambda _e: [action() for action in cleanup],
        )
    )
