"""History: every export, searchable and actionable."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components import media as media_ui
from components.ui import (
    card,
    chip,
    empty,
    fmt_bytes,
    icon_tile,
    screen,
    section_header,
)
from core import theme, tokens

_IMAGE = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".jxl"}
_VIDEO = {".mp4", ".m4v", ".mkv", ".mov", ".webm", ".avi", ".ts", ".flv"}
_AUDIO = {".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus", ".oga"}


def _kind_icon(path: str) -> ft.IconData:
    suffix = Path(path).suffix.lower()
    if suffix in _IMAGE:
        return ft.Icons.IMAGE_OUTLINED
    if suffix in _AUDIO:
        return ft.Icons.GRAPHIC_EQ_ROUNDED
    return ft.Icons.MOVIE_OUTLINED


def _job_card(controller, job) -> ft.Control:
    page = controller.page
    output = Path(job.output_path)
    title = output.name or job.title
    subtitle = f"{job.title} · {Path(job.input_path).name}"
    chips: list[ft.Control] = [
        chip(
            page,
            job.status.capitalize(),
            theme.ok(page)
            if job.status == "completed"
            else theme.danger(page)
            if job.status in ("failed", "interrupted")
            else theme.primary(page),
        )
    ]
    if job.output_size:
        chips.append(chip(page, fmt_bytes(job.output_size)))
    if job.running:
        chips.append(chip(page, "Working"))
    thumb_data: bytes | None = None
    if output.is_file() and output.suffix.lower() in _IMAGE:
        try:
            if output.stat().st_size <= 8 * 1024 * 1024:
                thumb_data = output.read_bytes()
        except OSError:
            thumb_data = None
    leading = (
        media_ui.thumb(page, thumb_data)
        if thumb_data is not None
        else icon_tile(page, _kind_icon(job.output_path), box=44)
    )
    rows: list[ft.Control] = [
        ft.Row(
            controls=[
                leading,
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(page),
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            subtitle,
                            size=tokens.FONT_XXS,
                            color=theme.text_dim(page),
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ],
                    spacing=1,
                    expand=True,
                ),
            ],
            spacing=tokens.SPACE_MD,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        ft.Row(controls=chips, wrap=True, spacing=tokens.SPACE_XS),
    ]
    if job.error:
        rows.append(
            ft.Text(
                job.error,
                size=tokens.FONT_XXS,
                color=theme.danger(page),
                max_lines=3,
                selectable=True,
            )
        )
    if job.running:
        if job.progress is not None:
            rows.append(
                ft.ProgressBar(
                    value=job.progress,
                    height=4,
                    color=theme.primary(page),
                    bgcolor=ft.Colors.with_opacity(0.12, theme.primary(page)),
                )
            )
        else:
            rows.append(
                ft.Text(
                    "Working… this engine transcode has no percentage",
                    size=tokens.FONT_XXS,
                    color=theme.text_dim(page),
                )
            )
    actions: list[ft.Control] = []
    if job.status == "completed":
        actions.extend(
            [
                ft.FilledButton(
                    "View",
                    icon=ft.Icons.VISIBILITY_OUTLINED,
                    on_click=lambda _e: controller.open_result(job),
                ),
                ft.TextButton(
                    "Save",
                    icon=ft.Icons.SAVE_ALT_ROUNDED,
                    on_click=lambda _e: page.run_task(controller.save_job, job),
                ),
                ft.TextButton(
                    "Share",
                    icon=ft.Icons.SHARE_ROUNDED,
                    on_click=lambda _e: page.run_task(controller.share_job, job),
                ),
            ]
        )
    if job.cancellable:
        actions.append(
            ft.TextButton(
                "Cancel",
                icon=ft.Icons.CLOSE_ROUNDED,
                on_click=lambda _e: controller.cancel_job(job.id),
            )
        )
    actions.append(
        ft.TextButton(
            "Delete",
            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
            on_click=lambda _e: _confirm_delete(controller, job),
        )
    )
    if actions:
        rows.append(ft.Row(controls=actions, wrap=True, spacing=tokens.SPACE_SM))
    return card(page, ft.Column(controls=rows, spacing=tokens.SPACE_SM))


def _confirm_delete(controller, job) -> None:
    page = controller.page

    def remove(_event=None) -> None:
        page.pop_dialog()
        controller.delete_job(job.id)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("Remove this job from history?"),
            content=ft.Text(
                "The output file stays on this device; only the history entry is removed."
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton("Remove", on_click=remove),
            ],
        )
    )


def build_history(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    query = ft.TextField(
        hint_text="Search by file or output name",
        prefix_icon=ft.Icons.SEARCH_ROUNDED,
        dense=True,
        border=ft.OutlineInputBorder(border_radius=tokens.RADIUS_PILL),
        on_change=lambda e: refresh_list(),
    )
    state = {"filter": "All"}
    list_host = ft.Column(spacing=tokens.SPACE_SM)

    def refresh_list() -> None:
        needle = (query.value or "").strip().lower()
        items = []
        for job in st.jobs:
            if state["filter"] == "Running" and job.finished:
                continue
            if state["filter"] == "Done" and job.status != "completed":
                continue
            if state["filter"] == "Failed" and job.status not in ("failed", "interrupted"):
                continue
            text = f"{job.input_path} {job.output_path} {job.title}".lower()
            if needle and needle not in text:
                continue
            items.append(job)
        list_host.controls = [_job_card(controller, job) for job in items]
        if not items:
            list_host.controls = [
                empty(
                    page,
                    "Nothing here yet",
                    "Run a tool and your exports will appear in this list.",
                    ft.FilledButton(
                        "Choose media",
                        icon=ft.Icons.ADD_ROUNDED,
                        on_click=lambda _e: controller.request_media("inspector"),
                    ),
                )
            ]
        try:
            list_host.update()
        except Exception:
            pass

    def choose_filter(value: str) -> None:
        state["filter"] = value
        refresh_list()

    filters = ft.Row(
        controls=[
            ft.SegmentedButton(
                selected=[state["filter"]],
                allow_multiple_selection=False,
                show_selected_icon=False,
                segments=[
                    ft.Segment(value=value, label=ft.Text(value))
                    for value in ("All", "Running", "Done", "Failed")
                ],
                on_change=lambda e: choose_filter(next(iter(e.control.selected))),
            )
        ],
        scroll=ft.ScrollMode.AUTO,
    )
    refresh_list()
    controls = [
        section_header(
            page,
            "Your exports",
            "Everything stays on this device until you delete it",
            action=ft.TextButton(
                "Clear finished",
                icon=ft.Icons.DELETE_SWEEP_ROUNDED,
                on_click=lambda _e: controller.clear_finished(),
            )
            if any(job.finished for job in st.jobs)
            else None,
        ),
        query,
        filters,
        list_host,
    ]
    if not st.jobs:
        return empty(
            page,
            "No history yet",
            "Pick a video, audio file or photo and run a tool. Finished exports and their facts stay here.",
            ft.FilledButton(
                "Choose media",
                icon=ft.Icons.ADD_ROUNDED,
                on_click=lambda _e: controller.request_media("inspector"),
            ),
            icon=ft.Icons.HISTORY_ROUNDED,
        )
    return screen(page, controls)
