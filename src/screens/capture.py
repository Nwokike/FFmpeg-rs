"""Capture media with the device camera or microphone.

The engine transcodes files; these Flutter extensions acquire the input file.
Camera capture is Android/web only. Audio recording is available where the
flet-audio-recorder platform backend is supported.
"""

from __future__ import annotations

import time
from pathlib import Path

import flet as ft

from components.ui import card, section
from core import theme, tokens
from core.storage_paths import cache_dir


def _captures_dir() -> Path:
    path = cache_dir() / "captures"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _camera_available(page: ft.Page) -> bool:
    try:
        return page.web or page.platform in (
            ft.PagePlatform.ANDROID,
            ft.PagePlatform.ANDROID_TV,
        )
    except Exception:
        return False


def _save_bytes(data: bytes, suffix: str) -> Path:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = _captures_dir() / f"capture-{stamp}.{suffix.lstrip('.')}"
    path.write_bytes(data)
    return path


def show_capture_chooser(controller) -> None:
    page = controller.page
    camera_available = _camera_available(page)
    page.show_dialog(
        ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.VIDEOCAM, color=theme.primary(page)),
                    ft.Text(
                        "Capture media",
                        size=tokens.FONT_LG,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Record a new source, then open it in the studio like any picked file.",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                    card(
                        page,
                        ft.ListTile(
                            content_padding=0,
                            leading=ft.Icon(
                                ft.Icons.PHOTO_CAMERA_ROUNDED,
                                color=theme.primary(page),
                            ),
                            title=ft.Text("Camera", size=tokens.FONT_SM),
                            subtitle=ft.Text(
                                "Photo or video with sound"
                                if camera_available
                                else "Android only in this build",
                                size=tokens.FONT_XS,
                                color=theme.text_dim(page),
                            ),
                            trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED),
                            disabled=not camera_available,
                            on_click=lambda _event: (page.pop_dialog(), show_camera(controller)),
                        ),
                        padding=tokens.SPACE_SM,
                    ),
                    card(
                        page,
                        ft.ListTile(
                            content_padding=0,
                            leading=ft.Icon(ft.Icons.MIC_ROUNDED, color=theme.primary(page)),
                            title=ft.Text("Microphone", size=tokens.FONT_SM),
                            subtitle=ft.Text(
                                "Record a WAV source",
                                size=tokens.FONT_XS,
                                color=theme.text_dim(page),
                            ),
                            trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED),
                            on_click=lambda _event: (
                                page.pop_dialog(),
                                show_audio_recorder(controller),
                            ),
                        ),
                        padding=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_SM,
                tight=True,
            ),
            actions=[ft.TextButton("Cancel", on_click=lambda _event: page.pop_dialog())],
        )
    )


def show_camera(controller) -> None:
    page = controller.page
    try:
        import flet_camera as fc
        import flet_permission_handler as fph
    except ImportError:
        controller.show_snack("Camera extension is not installed")
        return

    camera = fc.Camera(preview_enabled=True)
    status = ft.Text("Starting camera…", size=tokens.FONT_XS, color=theme.text_dim(page))
    recording = {"on": False}
    cameras: list = []
    current = {"index": 0}

    photo_button = ft.FilledButton(
        "Take photo",
        icon=ft.Icons.PHOTO_CAMERA_ROUNDED,
        disabled=True,
        on_click=lambda _event: page.run_task(take_photo),
    )
    record_button = ft.OutlinedButton(
        "Record video",
        icon=ft.Icons.FIBER_MANUAL_RECORD_ROUNDED,
        disabled=True,
        on_click=lambda _event: page.run_task(toggle_recording),
    )
    switch_button = ft.IconButton(
        ft.Icons.CAMERA_FRONT_ROUNDED,
        tooltip="Switch camera",
        disabled=True,
        on_click=lambda _event: page.run_task(switch_camera),
    )

    permissions = fph.PermissionHandler()
    if permissions not in page.services:
        page.services.append(permissions)

    def close_dialog(_event=None) -> None:
        page.run_task(_stop_preview)
        page.pop_dialog()

    def set_status(text: str, error: bool = False) -> None:
        status.value = text
        status.color = theme.warn(page) if error else theme.text_dim(page)
        try:
            status.update()
        except Exception:
            pass

    def camera_state(event) -> None:
        error = getattr(event, "error_description", None)
        if error:
            set_status(str(error), error=True)

    camera.on_state_change = camera_state

    async def _stop_preview() -> None:
        try:
            if recording["on"]:
                await camera.stop_video_recording()
                recording["on"] = False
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
                (i for i, item in enumerate(cameras) if str(item.lens_direction).endswith("back")),
                0,
            )
            current["index"] = index
            await camera.initialize(
                cameras[index],
                fc.ResolutionPreset.HIGH,
                enable_audio=has_microphone,
            )
            photo_button.disabled = False
            record_button.disabled = False
            switch_button.disabled = len(cameras) < 2
            set_status(
                "Camera ready"
                if has_microphone
                else "Camera ready · video records without sound (microphone denied)"
            )
            page.update()
        except Exception as exc:
            set_status(f"Camera could not start: {exc}", error=True)

    async def take_photo() -> None:
        try:
            set_status("Taking photo…")
            data = await camera.take_picture()
            path = _save_bytes(data, "jpg")
        except Exception as exc:
            set_status(f"Photo failed: {exc}", error=True)
            return
        close_dialog()
        controller.set_media(str(path))
        controller.show_snack(f"Captured {path.name}")

    async def toggle_recording() -> None:
        if not recording["on"]:
            try:
                await camera.prepare_for_video_recording()
                await camera.start_video_recording()
            except Exception as exc:
                set_status(f"Recording failed: {exc}", error=True)
                return
            recording["on"] = True
            record_button.text = "Stop recording"
            record_button.icon = ft.Icons.STOP_CIRCLE_ROUNDED
            record_button.style = ft.ButtonStyle(color=theme.warn(page))
            set_status("Recording video…")
            page.update()
            return
        try:
            data = await camera.stop_video_recording()
        except Exception as exc:
            set_status(f"Could not stop recording: {exc}", error=True)
            return
        recording["on"] = False
        suffix = fc.detect_video_extension(data)
        if suffix == "bin":
            suffix = "mp4"
        path = _save_bytes(data, suffix)
        close_dialog()
        controller.set_media(str(path))
        controller.show_snack(f"Recorded {path.name}")

    async def switch_camera() -> None:
        if len(cameras) < 2:
            return
        current["index"] = (current["index"] + 1) % len(cameras)
        try:
            await camera.set_description(cameras[current["index"]])
            set_status("Camera switched")
        except Exception as exc:
            set_status(f"Switch failed: {exc}", error=True)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                "Camera",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
                color=theme.text(page),
            ),
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=camera,
                        height=300,
                        border_radius=tokens.RADIUS_MD,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        bgcolor=theme.BLACK,
                    ),
                    status,
                    ft.Row(
                        controls=[photo_button, record_button, switch_button],
                        wrap=True,
                        spacing=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_SM,
                tight=True,
            ),
            actions=[
                ft.TextButton("Close", on_click=close_dialog),
            ],
            on_dismiss=lambda _event: page.run_task(_stop_preview),
        )
    )
    page.run_task(start_camera)


def show_audio_recorder(controller) -> None:
    page = controller.page
    try:
        import flet_audio_recorder as far
    except ImportError:
        controller.show_snack("Audio recorder extension is not installed")
        return

    recorder = far.AudioRecorder(
        configuration=far.AudioRecorderConfiguration(
            encoder=far.AudioEncoder.WAV,
            channels=2,
            sample_rate=48000,
        )
    )
    if recorder not in page.services:
        page.services.append(recorder)

    status = ft.Text("Ready to record.", size=tokens.FONT_XS, color=theme.text_dim(page))
    elapsed = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))
    output = _captures_dir() / time.strftime("microphone-%Y%m%d-%H%M%S.wav")
    state = {"recording": False, "paused": False, "started": 0.0, "accum": 0.0}

    start_button = ft.FilledButton(
        "Start recording",
        icon=ft.Icons.MIC_ROUNDED,
        on_click=lambda _event: page.run_task(start_recording),
    )
    pause_button = ft.OutlinedButton(
        "Pause",
        icon=ft.Icons.PAUSE_ROUNDED,
        visible=False,
        on_click=lambda _event: page.run_task(toggle_pause),
    )
    stop_button = ft.OutlinedButton(
        "Stop and use",
        icon=ft.Icons.STOP_CIRCLE_ROUNDED,
        visible=False,
        on_click=lambda _event: page.run_task(stop_recording),
    )

    def set_status(text: str, error: bool = False) -> None:
        status.value = text
        status.color = theme.warn(page) if error else theme.text_dim(page)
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
            await __import__("asyncio").sleep(1)

    async def toggle_pause() -> None:
        if not state["recording"]:
            return
        try:
            if state["paused"]:
                await recorder.resume_recording()
                state["started"] = time.monotonic()
                state["paused"] = False
                pause_button.text = "Pause"
                pause_button.icon = ft.Icons.PAUSE_ROUNDED
                set_status("Recording…")
            else:
                await recorder.pause_recording()
                state["accum"] += time.monotonic() - state["started"]
                state["paused"] = True
                pause_button.text = "Resume"
                pause_button.icon = ft.Icons.PLAY_ARROW_ROUNDED
                set_status("Recording paused")
        except Exception as exc:
            set_status(f"Pause failed: {exc}", error=True)
            return
        page.update()

    async def start_recording() -> None:
        try:
            if not await recorder.has_permission():
                set_status("Microphone permission was not granted", error=True)
                return
            started = await recorder.start_recording(str(output))
            if not started:
                set_status("The recorder did not start", error=True)
                return
        except Exception as exc:
            set_status(f"Recording failed: {exc}", error=True)
            return
        state["recording"] = True
        state["paused"] = False
        state["started"] = time.monotonic()
        state["accum"] = 0.0
        start_button.visible = False
        pause_button.visible = True
        pause_button.text = "Pause"
        pause_button.icon = ft.Icons.PAUSE_ROUNDED
        stop_button.visible = True
        set_status("Recording…")
        page.update()
        page.run_task(tick)

    async def stop_recording() -> None:
        try:
            path = await recorder.stop_recording()
        except Exception as exc:
            set_status(f"Could not stop recording: {exc}", error=True)
            return
        state["recording"] = False
        state["paused"] = False
        saved = Path(path) if path else output
        page.pop_dialog()
        if saved.exists():
            controller.set_media(str(saved))
            controller.show_snack(f"Recorded {saved.name}")
        else:
            controller.show_snack("The recording file was not found")

    async def discard_recording() -> None:
        if not state["recording"]:
            return
        state["recording"] = False
        try:
            await recorder.cancel_recording()
        except Exception:
            pass

    def close_audio(_event=None) -> None:
        page.run_task(discard_recording)
        page.pop_dialog()

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                "Microphone",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
                color=theme.text(page),
            ),
            content=ft.Column(
                controls=[
                    section(page, "New audio source"),
                    ft.Text(
                        "Records a 48 kHz stereo WAV into the app cache, then "
                        "opens it in the studio.",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                    status,
                    elapsed,
                    ft.Row(
                        controls=[start_button, pause_button, stop_button],
                        spacing=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_SM,
                tight=True,
            ),
            actions=[ft.TextButton("Close", on_click=close_audio)],
            on_dismiss=lambda _event: page.run_task(discard_recording),
        )
    )
