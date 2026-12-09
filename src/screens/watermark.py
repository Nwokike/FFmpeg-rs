"""Watermark / image overlay using the engine's filter_complex overlay."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import card, empty, primary_button, screen, section_header
from core import targets as target_helpers
from core import theme, tokens

try:
    import remade_ffmpeg as rf
except Exception:
    rf = None


def _video_target(controller, preferred=("mp4", "mkv", "ts")):
    for wanted in preferred:
        for target in target_helpers.target_list(controller):
            if getattr(target, "kind", "") == "video" and target.format == wanted:
                return target
    for target in target_helpers.target_list(controller):
        if getattr(target, "kind", "") == "video" and target.format in ("mp4", "mkv", "ts"):
            return target
    return None


def build_watermark(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    session = st.media
    if session is None or not session.facts:
        return empty(
            page,
            "Choose a video or image first",
            "The overlay tool composites a second image over the loaded media.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.FOLDER_OPEN_ROUNDED,
                on_click=lambda _e: controller.request_media("watermark"),
            ),
            icon=ft.Icons.BRANDING_WATERMARK,
        )
    if rf is None:
        return empty(page, "Engine unavailable", st.engine_error or "remade_ffmpeg is not loaded.")
    facts = session.facts
    if not facts.has_video:
        return empty(page, "Not an image or video", "Choose a visual file to overlay.")
    target = _video_target(
        controller,
        ("mkv", "mp4", "ts") if facts.subtitle_count else ("mp4", "mkv", "ts"),
    )
    if target is None:
        return empty(page, "No video target", "The engine did not report a writable video target.")

    state = {"overlay": None, "overlay_size": (0, 0), "position": "Bottom right"}
    overlay_label = ft.Text(
        "No watermark image selected",
        size=tokens.FONT_XS,
        color=theme.text_dim(page),
    )
    overlay_preview = ft.Container(
        height=72,
        border_radius=tokens.RADIUS_MD,
        bgcolor=ft.Colors.with_opacity(0.06, theme.primary(page)),
        alignment=ft.Alignment.CENTER,
        content=ft.Icon(ft.Icons.IMAGE_OUTLINED, color=theme.primary(page)),
    )

    def choose_overlay(_e=None) -> None:
        page.run_task(_choose)

    async def _choose() -> None:
        path = await controller.media.pick_file(kind="image")
        if not path:
            return
        try:
            streams = await controller.engine.async_streams(path)
            video = next(
                (
                    stream
                    for stream in streams
                    if str(stream.media_type).rsplit(".", 1)[-1] == "video"
                ),
                None,
            )
            width = int(getattr(video, "width", 0) or 0)
            height = int(getattr(video, "height", 0) or 0)
        except Exception as exc:
            controller.show_snack(f"Could not read the overlay image: {exc}")
            return
        state["overlay"] = path
        state["overlay_size"] = (width, height)
        overlay_label.value = f"{Path(path).name} · {width}x{height}"
        try:
            overlay_preview.content = ft.Image(src=Path(path).read_bytes(), fit=ft.BoxFit.CONTAIN)
        except OSError:
            pass
        page.update()

    position = ft.Dropdown(
        label="Position",
        value="Bottom right",
        options=[
            ft.DropdownOption(key=key, text=key)
            for key in ("Top left", "Top right", "Bottom left", "Bottom right", "Center")
        ],
        on_select=lambda _e: state.__setitem__("position", position.value),
    )

    def offsets() -> tuple[int, int]:
        base_w, base_h = facts.width, facts.height
        over_w, over_h = state["overlay_size"]
        margin = max(12, int(min(base_w, base_h) * 0.03)) if base_w and base_h else 12
        pos = state["position"]
        if pos == "Top left":
            return margin, margin
        if pos == "Top right":
            return max(0, base_w - over_w - margin), margin
        if pos == "Bottom left":
            return margin, max(0, base_h - over_h - margin)
        if pos == "Center":
            return max(0, (base_w - over_w) // 2), max(0, (base_h - over_h) // 2)
        return max(0, base_w - over_w - margin), max(0, base_h - over_h - margin)

    def run(_e=None) -> None:
        if not state["overlay"]:
            controller.show_snack("Choose a watermark image first")
            return
        try:
            codec = next(
                (
                    item
                    for item in controller.engine.codecs()
                    if item.can_encode
                    and str(item.media_type).rsplit(".", 1)[-1] == "video"
                    and item.name in ("h264", "hevc", "vp9")
                ),
                None,
            )
            if codec is None:
                controller.show_snack("No video encoder available for the overlay")
                return
            x, y = offsets()
            disabled = list(target_helpers.dropped_stream_types(target))
            if facts.subtitle_count and target.format in ("mp4", "mov"):
                disabled.append("subtitle")
            disabled = list(dict.fromkeys(disabled))
            output = controller.output_for(
                f"{Path(session.path).stem}-watermark",
                target_helpers.target_extension(target),
            )
            spec = rf.TranscodeSpec(
                [rf.InputSpec(session.path), rf.InputSpec(state["overlay"])],
                [
                    rf.OutputSpec(
                        str(output),
                        format=target.format,
                        video_codec=rf.StreamCodec(rf.CodecId(codec.name), {}),
                        audio_codec=rf.StreamCodec(rf.CodecId("aac"), {})
                        if facts.has_audio
                        else None,
                        filter_complex=f"overlay={x}:{y}",
                        disabled=disabled,
                        overwrite=True,
                    )
                ],
            )
            controller.start_transcode(spec, session.path, str(output), label="Watermark")
        except Exception as exc:
            controller.show_snack(str(exc))

    controls = [
        section_header(
            page,
            "Watermark",
            "The engine composites the watermark image over every frame.",
            action=ft.TextButton(
                "Change",
                icon=ft.Icons.SWAP_HORIZ_ROUNDED,
                on_click=lambda _e: controller.request_media("watermark"),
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
                        "Watermark image",
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    ft.Row(
                        controls=[
                            ft.Container(content=overlay_preview, expand=True),
                            ft.OutlinedButton(
                                "Choose",
                                icon=ft.Icons.IMAGE_OUTLINED,
                                on_click=choose_overlay,
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    ),
                    overlay_label,
                    position,
                    ft.Text(
                        "Positions are computed from the source and watermark dimensions. "
                        "The engine's overlay is numeric, so this is exact for the selected file.",
                        size=tokens.FONT_XXS,
                        color=theme.text_dim(page),
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        primary_button(
            page,
            "Apply watermark",
            icon=ft.Icons.BRANDING_WATERMARK,
            on_click=run,
            expand=True,
        ),
    ]
    return screen(page, controls)
