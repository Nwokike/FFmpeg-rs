"""Extract audio, a still frame or a GIF from the loaded media."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import card, empty, field, primary_button, screen, section_header
from core import targets as target_helpers
from core import theme, tokens

try:
    import remade_ffmpeg as rf
except Exception:
    rf = None

_IMAGE_CODECS = ("jpeg", "mjpeg", "png", "webp", "avif")


def _audio_targets(controller):
    return [
        target
        for target in target_helpers.target_list(controller)
        if getattr(target, "kind", "") == "audio"
    ]


def _audio_codec_for(controller, target) -> str:
    name = target_helpers.codec_from_args(target, "audio")
    if name and name != "copy":
        return name
    try:
        fmt = controller.engine.format(target.format)
        for codec in controller.engine.codecs():
            if not codec.can_encode:
                continue
            if str(codec.media_type).rsplit(".", 1)[-1] != "audio":
                continue
            if fmt.mux_caps.accepts(codec.id):
                return codec.name
    except Exception:
        pass
    return "aac"


def _format_by_name(controller, names):
    try:
        formats = controller.engine.formats()
    except Exception:
        return None
    for wanted in names:
        for fmt in formats:
            if fmt.name == wanted and fmt.can_mux:
                return fmt
    return None


def _still_pair(controller):
    try:
        formats = controller.engine.formats()
        codecs = controller.engine.codecs()
    except Exception:
        return None, None
    for wanted in _IMAGE_CODECS:
        for fmt in formats:
            if not fmt.can_mux:
                continue
            try:
                if not fmt.mux_caps.still_image:
                    continue
            except Exception:  # noqa: S112 - capability probe
                continue
            if wanted not in (fmt.name, *getattr(fmt, "extensions", [])):
                continue
            for codec in codecs:
                if not codec.can_encode:
                    continue
                if str(codec.media_type).rsplit(".", 1)[-1] != "video":
                    continue
                if codec.name.lower() in (wanted, "mjpeg" if wanted == "jpeg" else wanted):
                    try:
                        if fmt.mux_caps.accepts(codec.id):
                            return fmt, codec
                    except Exception:  # noqa: S112 - capability probe
                        continue
    return None, None


def _gif_target(controller):
    try:
        for fmt in controller.engine.formats():
            if fmt.name in ("gif", "webp") and fmt.can_mux:
                return fmt
    except Exception:
        pass
    return None


def build_extract(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or not session.facts:
        return empty(
            page,
            "Choose media first",
            "Extract audio, a still frame or a GIF from a video or audio file.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("extract"),
            ),
            icon=ft.Icons.FILE_DOWNLOAD_OUTLINED,
        )
    if rf is None:
        return empty(page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not loaded.")
    facts = session.facts
    if not facts.has_video and not facts.has_audio:
        return empty(page, "Nothing to extract", "This file has no audio or video streams.")

    audio_targets = _audio_targets(controller) if facts.has_audio else []
    still_format, still_codec = _still_pair(controller) if facts.has_video else (None, None)
    gif_format = _gif_target(controller) if facts.has_video else None

    mode = {"value": "Audio" if audio_targets else "Snapshot"}
    host = ft.Column(spacing=tokens.SPACE_MD, expand=True)

    def panel_audio() -> ft.Control:
        if not audio_targets:
            return ft.Text(
                "This engine build has no audio output target for this file.",
                color=theme.text_dim(page),
            )
        format_dd = ft.Dropdown(
            label="Audio format",
            value=audio_targets[0].format,
            options=[
                ft.DropdownOption(
                    key=target.format,
                    text=f"{target.format.upper()} · {target_helpers.target_extension(target)}",
                )
                for target in audio_targets
            ],
        )
        bitrate = ft.Dropdown(
            label="Bitrate",
            value="192k",
            options=[
                ft.DropdownOption(key=value, text=value)
                for value in ("96k", "128k", "160k", "192k", "256k", "320k")
            ],
        )
        rate = ft.Dropdown(
            label="Sample rate",
            value="48000",
            options=[
                ft.DropdownOption(key=value, text=f"{int(value) / 1000:g} kHz")
                for value in ("44100", "48000", "96000")
            ],
        )
        channels = ft.Dropdown(
            label="Channels",
            value="keep",
            options=[
                ft.DropdownOption(key="keep", text="Keep source"),
                ft.DropdownOption(key="1", text="Mono"),
                ft.DropdownOption(key="2", text="Stereo"),
            ],
        )
        volume = ft.Slider(
            min=-30,
            max=12,
            divisions=42,
            value=0,
            label="{value} dB",
            active_color=theme.primary(page),
        )
        start = field(page, "Start (seconds)", "0")
        end = field(page, "End (seconds)")

        def run(_e=None) -> None:
            try:
                target = next(
                    (item for item in audio_targets if item.format == format_dd.value),
                    audio_targets[0],
                )
                codec_name = _audio_codec_for(controller, target)
                options = {}
                if target.format not in ("flac", "wav", "aiff", "caf", "alac"):
                    options["b"] = bitrate.value or "192k"
                volume_db = float(volume.value or 0)
                audio_filters = f"volume={volume_db}dB" if volume_db else None
                audio = rf.StreamCodec(rf.CodecId(codec_name), options)
                start_s = float(start.value or 0)
                end_s = float(end.value) if (end.value or "").strip() else None
                output = controller.output_for(
                    f"{Path(session.path).stem}-audio",
                    target_helpers.target_extension(target),
                )
                spec = rf.TranscodeSpec(
                    [rf.InputSpec(session.path)],
                    [
                        rf.OutputSpec(
                            str(output),
                            format=target.format,
                            audio_codec=audio,
                            disabled=["video", "subtitle"],
                            audio_rate=int(rate.value) if rate.value else None,
                            audio_channels=None
                            if channels.value == "keep"
                            else int(channels.value),
                            audio_filters=audio_filters,
                            trim_start=start_s or None,
                            trim_end=end_s,
                            overwrite=True,
                        )
                    ],
                )
                controller.start_transcode(spec, session.path, str(output), label="Extract audio")
            except Exception as exc:
                controller.show_snack(str(exc))

        return ft.Column(
            controls=[
                card(
                    page,
                    ft.Column(
                        controls=[
                            format_dd,
                            ft.ResponsiveRow(
                                controls=[bitrate, rate, channels],
                                spacing=tokens.SPACE_SM,
                                run_spacing=tokens.SPACE_SM,
                            ),
                            ft.Text(
                                "Volume",
                                size=tokens.FONT_XS,
                                color=theme.text_dim(page),
                            ),
                            volume,
                            ft.ResponsiveRow(
                                controls=[start, end],
                                spacing=tokens.SPACE_SM,
                                run_spacing=tokens.SPACE_SM,
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    ),
                ),
                primary_button(
                    page,
                    "Extract audio",
                    icon=ft.Icons.AUDIOTRACK_ROUNDED,
                    on_click=run,
                    expand=True,
                ),
            ],
            spacing=tokens.SPACE_MD,
        )

    def panel_snapshot() -> ft.Control:
        if still_format is None or still_codec is None:
            return ft.Text(
                "This engine build cannot write a still image.", color=theme.text_dim(page)
            )
        at = field(page, "Time (seconds)", "0")
        width = field(page, "Width", "1280", hint="Use 0 to keep the source width")

        def run(_e=None) -> None:
            try:
                extension = (getattr(still_format, "extensions", None) or [still_format.name])[0]
                output = controller.output_for(
                    f"{Path(session.path).stem}-frame", extension.lstrip(".")
                )
                width_value = int(width.value or 0)
                filters = f"scale={width_value}:-1" if width_value > 0 else None
                spec = rf.TranscodeSpec(
                    [rf.InputSpec(session.path)],
                    [
                        rf.OutputSpec(
                            str(output),
                            format=still_format.name,
                            video_codec=rf.StreamCodec(rf.CodecId(still_codec.name), {}),
                            video_filters=filters,
                            disabled=["audio", "subtitle"],
                            max_video_frames=1,
                            trim_start=float(at.value or 0),
                            overwrite=True,
                        )
                    ],
                )
                controller.start_transcode(spec, session.path, str(output), label="Snapshot")
            except Exception as exc:
                controller.show_snack(str(exc))

        return ft.Column(
            controls=[
                card(
                    page,
                    ft.Column(
                        controls=[
                            ft.Text(
                                "A single frame is encoded as a still image.",
                                size=tokens.FONT_XS,
                                color=theme.text_dim(page),
                            ),
                            ft.ResponsiveRow(
                                controls=[at, width],
                                spacing=tokens.SPACE_SM,
                                run_spacing=tokens.SPACE_SM,
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    ),
                ),
                primary_button(
                    page,
                    "Save still frame",
                    icon=ft.Icons.IMAGE_OUTLINED,
                    on_click=run,
                    expand=True,
                ),
            ],
            spacing=tokens.SPACE_MD,
        )

    def panel_gif() -> ft.Control:
        if gif_format is None:
            return ft.Text("This engine build cannot write GIF.", color=theme.text_dim(page))
        fps = ft.Dropdown(
            label="Frame rate",
            value="12",
            options=[
                ft.DropdownOption(key=value, text=f"{value} fps")
                for value in ("8", "10", "12", "15", "20")
            ],
        )
        width = field(page, "Width", "480")
        start = field(page, "Start (seconds)", "0")
        end = field(page, "End (seconds)")

        def run(_e=None) -> None:
            try:
                output = controller.output_for(f"{Path(session.path).stem}-clip", "gif")
                spec = rf.TranscodeSpec(
                    [rf.InputSpec(session.path)],
                    [
                        rf.OutputSpec(
                            str(output),
                            format=gif_format.name,
                            video_codec=rf.StreamCodec(rf.CodecId("gif"), {}),
                            video_filters=f"scale={int(width.value or 480)}:-1",
                            disabled=["audio", "subtitle"],
                            frame_rate=(int(fps.value or 12), 1),
                            trim_start=float(start.value or 0),
                            trim_end=float(end.value) if (end.value or "").strip() else None,
                            overwrite=True,
                        )
                    ],
                )
                controller.start_transcode(spec, session.path, str(output), label="GIF")
            except Exception as exc:
                controller.show_snack(str(exc))

        return ft.Column(
            controls=[
                card(
                    page,
                    ft.Column(
                        controls=[
                            ft.ResponsiveRow(
                                controls=[fps, width],
                                spacing=tokens.SPACE_SM,
                                run_spacing=tokens.SPACE_SM,
                            ),
                            ft.ResponsiveRow(
                                controls=[start, end],
                                spacing=tokens.SPACE_SM,
                                run_spacing=tokens.SPACE_SM,
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    ),
                ),
                primary_button(
                    page,
                    "Make GIF",
                    icon=ft.Icons.GIF_ROUNDED,
                    on_click=run,
                    expand=True,
                ),
            ],
            spacing=tokens.SPACE_MD,
        )

    def render_mode() -> None:
        if mode["value"] == "Audio":
            host.controls = [panel_audio()]
        elif mode["value"] == "Snapshot":
            host.controls = [panel_snapshot()]
        else:
            host.controls = [panel_gif()]
        try:
            host.update()
        except Exception:
            pass

    segments = []
    if audio_targets:
        segments.append(ft.Segment(value="Audio", label=ft.Text("Audio")))
    if still_format is not None:
        segments.append(ft.Segment(value="Snapshot", label=ft.Text("Snapshot")))
    if gif_format is not None:
        segments.append(ft.Segment(value="GIF", label=ft.Text("GIF")))
    if not segments:
        return empty(
            page,
            "No extract mode",
            "The engine did not report an audio, still or GIF output for this file.",
        )
    if mode["value"] not in [segment.value for segment in segments]:
        mode["value"] = segments[0].value

    selector = ft.SegmentedButton(
        segments=segments,
        selected=[mode["value"]],
        allow_multiple_selection=False,
        show_selected_icon=False,
        on_change=lambda e: (
            mode.__setitem__("value", next(iter(e.control.selected))),
            render_mode(),
        ),
    )
    render_mode()
    controls = [
        section_header(
            page,
            "Extract",
            "Audio, a single still frame, or a short animated GIF",
            action=ft.TextButton(
                "Change",
                icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                on_click=lambda _e: controller.request_media("extract"),
            ),
        ),
        media_ui.media_hero(
            page, session, height=160, on_preview=lambda _e: controller.open_media_preview()
        ),
        selector,
        host,
    ]
    return screen(page, controls)
