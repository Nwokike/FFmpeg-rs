"""Filters: visual controls for every filter the engine implements."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import (
    card,
    empty,
    field,
    primary_button,
    screen,
    section_header,
)
from core import targets as target_helpers
from core import theme, tokens

try:
    import remade_ffmpeg as rf
except Exception:
    rf = None

_ROTATIONS = ("None", "90° right", "180°", "90° left")
_SCALES = ("Source", "1080p", "720p", "480p", "Custom")
_CROPS = ("None", "1:1", "16:9", "9:16", "Custom")


def _chip(page: ft.Page, label: str, selected: bool, on_click) -> ft.Control:
    return ft.Container(
        content=ft.Text(
            label,
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_600,
            color=theme.on_primary(page) if selected else theme.text(page),
        ),
        padding=ft.Padding.symmetric(horizontal=10, vertical=7),
        border_radius=tokens.RADIUS_SM,
        bgcolor=theme.primary(page) if selected else theme.surface_alt(page),
        border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
        ink=True,
        on_click=on_click,
    )


def _encoder_names(controller, media_type: str) -> list[str]:
    try:
        return [
            codec.name
            for codec in controller.engine.codecs()
            if codec.can_encode and str(codec.media_type).rsplit(".", 1)[-1] == media_type
        ]
    except Exception:
        return []


def build_filters(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or session.facts is None:
        return empty(
            page,
            "Choose media first",
            "Filters shape the picture and sound. Pick a video, image or audio file.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("filters"),
            ),
            icon=ft.Icons.TUNE_ROUNDED,
        )
    if rf is None:
        return empty(page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not loaded.")
    facts = session.facts
    targets = target_helpers.target_list(controller)
    video_targets = [item for item in targets if getattr(item, "kind", "") == "video"] or targets
    default = target_helpers.default_target(controller, video_targets)
    default_index = video_targets.index(default) if default in video_targets else 0

    state = {
        "target": default_index,
        "rotate": "None",
        "hflip": False,
        "vflip": False,
        "scale": "Source",
        "crop": "None",
        "gray": False,
        "negate": False,
    }
    summary = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))
    target_dd = ft.Dropdown(
        label="Output format",
        value=str(default_index),
        options=[
            ft.DropdownOption(
                key=str(index),
                text=f"{item.format.upper()} · {getattr(item, 'fidelity', '')}",
            )
            for index, item in enumerate(video_targets)
        ],
        on_select=lambda event: choose_target(int(event.control.value)),
    )
    rotate_dd = ft.Dropdown(
        label="Rotate",
        value="None",
        options=[ft.DropdownOption(key=value, text=value) for value in _ROTATIONS],
        on_select=lambda event: choose("rotate", event.control.value),
    )
    scale_dd = ft.Dropdown(
        label="Scale",
        value="Source",
        options=[ft.DropdownOption(key=value, text=value) for value in _SCALES],
        on_select=lambda event: choose("scale", event.control.value),
    )
    crop_dd = ft.Dropdown(
        label="Crop",
        value="None",
        options=[ft.DropdownOption(key=value, text=value) for value in _CROPS],
        on_select=lambda event: choose("crop", event.control.value),
    )
    custom_scale = field(page, "Custom scale", hint="1280:720 or -1:720")
    custom_crop = field(page, "Custom crop", hint="640:360:0:0")
    video_custom = field(page, "Extra video filters", hint="pad=...,format=yuv420p")
    audio_custom = field(page, "Extra audio filters", hint="volume=-3dB")
    volume = ft.Slider(
        min=-30,
        max=12,
        divisions=42,
        value=0,
        label="{value} dB",
        active_color=theme.primary(page),
    )
    audio_rate = ft.Dropdown(
        label="Sample rate",
        value="Keep",
        options=[
            ft.DropdownOption(key="Keep", text="Keep source"),
            ft.DropdownOption(key="44100", text="44.1 kHz"),
            ft.DropdownOption(key="48000", text="48 kHz"),
            ft.DropdownOption(key="96000", text="96 kHz"),
        ],
    )
    video_names = ["copy", *_encoder_names(controller, "video")]
    audio_names = ["copy", *_encoder_names(controller, "audio")]
    video_codec = ft.Dropdown(
        label="Video codec",
        value=video_names[0] if video_names else "copy",
        options=[ft.DropdownOption(key=name, text=name) for name in video_names],
    )
    audio_codec = ft.Dropdown(
        label="Audio codec",
        value=audio_names[0] if audio_names else "copy",
        options=[ft.DropdownOption(key=name, text=name) for name in audio_names],
    )

    def choose(key: str, value) -> None:
        state[key] = value
        update_summary()

    def choose_target(index: int) -> None:
        state["target"] = index
        update_summary()

    def chain() -> tuple[str, str]:
        video_parts: list[str] = []
        if state["rotate"] == "90° right":
            video_parts.append("transpose=1")
        elif state["rotate"] == "180°":
            video_parts.extend(["transpose=1", "transpose=1"])
        elif state["rotate"] == "90° left":
            video_parts.append("transpose=2")
        if state["hflip"]:
            video_parts.append("hflip")
        if state["vflip"]:
            video_parts.append("vflip")
        if state["scale"] == "1080p":
            video_parts.append("scale=-1:1080")
        elif state["scale"] == "720p":
            video_parts.append("scale=-1:720")
        elif state["scale"] == "480p":
            video_parts.append("scale=-1:480")
        elif state["scale"] == "Custom" and custom_scale.value.strip():
            video_parts.append(f"scale={custom_scale.value.strip()}")
        if state["crop"] != "None":
            if state["crop"] == "Custom":
                crop = custom_crop.value.strip()
            else:
                width, height = facts.width, facts.height
                if not width or not height:
                    crop = ""
                elif state["crop"] == "1:1":
                    side = min(width, height) // 2 * 2
                    crop = f"{side}:{side}:{(width - side) // 2}:{(height - side) // 2}"
                elif state["crop"] == "16:9":
                    crop_w = width if width / height <= 16 / 9 else int(height * 16 / 9) // 2 * 2
                    crop_h = int(crop_w * 9 / 16) // 2 * 2
                    crop = f"{crop_w}:{crop_h}:{(width - crop_w) // 2}:{(height - crop_h) // 2}"
                else:
                    crop_h = height if height / width <= 16 / 9 else int(width * 16 / 9) // 2 * 2
                    crop_w = int(crop_h * 9 / 16) // 2 * 2
                    crop = f"{crop_w}:{crop_h}:{(width - crop_w) // 2}:{(height - crop_h) // 2}"
            if crop:
                video_parts.append(f"crop={crop}")
        if state["gray"]:
            video_parts.append("gray")
        if state["negate"]:
            video_parts.append("negate")
        if video_custom.value.strip():
            video_parts.append(video_custom.value.strip())
        audio_parts: list[str] = []
        volume_db = float(volume.value or 0)
        if volume_db:
            audio_parts.append(f"volume={volume_db}dB")
        if audio_rate.value and audio_rate.value != "Keep":
            audio_parts.append(f"aresample={audio_rate.value}")
        if audio_custom.value.strip():
            audio_parts.append(audio_custom.value.strip())
        return ",".join(video_parts), ",".join(audio_parts)

    def update_summary() -> None:
        video_chain, audio_chain = chain()
        details: list[str] = []
        if video_chain and facts.width and facts.height:
            try:
                dims = rf.FilterChain(video_chain).output_dims(facts.width, facts.height)
                if dims[0] and dims[1]:
                    details.append(f"{dims[0]}x{dims[1]}")
            except Exception:
                pass
        if audio_chain:
            try:
                rate = rf.AudioFilterChain(audio_chain).resample_target()
                if rate:
                    details.append(f"{rate} Hz")
            except Exception:
                pass
        summary.value = "Video: " + (video_chain or "none") + "\nAudio: " + (audio_chain or "none")
        if details:
            summary.value += "\nOutput: " + " · ".join(details)
        try:
            summary.update()
        except Exception:
            pass

    def toggle(key: str) -> None:
        state[key] = not state[key]
        rebuild_toggles()

    toggles_host = ft.Row(spacing=tokens.SPACE_XS, wrap=True)

    def rebuild_toggles() -> None:
        toggles_host.controls = [
            _chip(page, "Flip H", state["hflip"], lambda _e: toggle("hflip")),
            _chip(page, "Flip V", state["vflip"], lambda _e: toggle("vflip")),
            _chip(page, "Grayscale", state["gray"], lambda _e: toggle("gray")),
            _chip(page, "Negate", state["negate"], lambda _e: toggle("negate")),
        ]
        try:
            toggles_host.update()
        except Exception:
            pass

    def run(_event=None) -> None:
        try:
            target = video_targets[state["target"]]
            video_chain, audio_chain = chain()
            target_video = target_helpers.codec_from_args(target, "video")
            target_audio = target_helpers.codec_from_args(target, "audio")
            video_name = (
                video_codec.value
                if video_chain and video_codec.value != "copy"
                else target_video or "h264"
            )
            audio_name = (
                audio_codec.value
                if audio_chain and audio_codec.value != "copy"
                else target_audio or "aac"
            )
            output = controller.output_for(
                f"{Path(session.path).stem}-filtered",
                target_helpers.target_extension(target),
            )
            spec = rf.TranscodeSpec(
                [rf.InputSpec(session.path)],
                [
                    rf.OutputSpec(
                        str(output),
                        format=target.format,
                        video_codec=rf.StreamCodec(rf.CodecId(video_name), {})
                        if facts.has_video
                        else None,
                        audio_codec=rf.StreamCodec(rf.CodecId(audio_name), {})
                        if facts.has_audio
                        else None,
                        video_filters=video_chain or None,
                        audio_filters=audio_chain or None,
                        disabled=target_helpers.dropped_stream_types(target),
                        overwrite=True,
                    )
                ],
            )
            controller.start_transcode(spec, session.path, str(output), label="Filters")
        except Exception as exc:
            controller.show_snack(str(exc))

    for control in (custom_scale, custom_crop, video_custom, audio_custom):
        control.on_change = lambda _e: update_summary()
    volume.on_change = lambda _e: update_summary()
    audio_rate.on_select = lambda _e: update_summary()
    rebuild_toggles()
    update_summary()

    controls = [
        section_header(
            page,
            "Filters",
            "Only filters implemented by rff-filter are offered",
            action=ft.TextButton(
                "Change",
                icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                on_click=lambda _e: controller.request_media("filters"),
            ),
        ),
        media_ui.media_hero(
            page, session, height=160, on_preview=lambda _e: controller.open_media_preview()
        ),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        "Picture",
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    ft.ResponsiveRow(
                        controls=[rotate_dd, scale_dd, crop_dd],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
                    ),
                    ft.ResponsiveRow(
                        controls=[custom_scale, custom_crop],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
                    ),
                    toggles_host,
                    video_custom,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        "Sound",
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    ft.Text("Volume", size=tokens.FONT_XS, color=theme.text_dim(page)),
                    volume,
                    audio_rate,
                    audio_custom,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    target_dd,
                    ft.ResponsiveRow(
                        controls=[video_codec, audio_codec],
                        spacing=tokens.SPACE_SM,
                        run_spacing=tokens.SPACE_SM,
                    ),
                    summary,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        primary_button(
            page,
            "Apply filters",
            icon=ft.Icons.TUNE_ROUNDED,
            on_click=run,
            expand=True,
        ),
    ]
    return screen(page, controls)
