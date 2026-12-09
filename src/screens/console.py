"""Console: the Colab-style notebook over the FFmpeg engine.

Each cell is editable. Play plans the command, the plan is reviewed in place,
then Run queue it and the engine's real output appears in the cell's OUTPUT
panel. Ctrl+Enter / Ctrl+Shift+Enter are wired in the controller.
"""

from __future__ import annotations

import flet as ft

from components.ui import fmt_bytes
from core import theme, tokens

# The output panel is always terminal-dark, regardless of app theme.
_OUTPUT_OK = "#A6E3A1"
_OUTPUT_WARN = "#F59E0B"
_OUTPUT_ERROR = "#FFB4AB"

_HELP = (
    "Ctrl+Enter plan · Ctrl+Shift+Enter plan and run · F1 help. "
    "Flags: -i, -c/-c:v/-c:a/-c:s, -map, -vn/-an/-sn/-dn, -ss/-t/-to, "
    "-r, -frames:v, -s, -pix_fmt, -vf, -af, -filter_complex, -metadata, "
    "-movflags, -map_chapters, -f, -y/-n, -ar, -ac, -b:v, -b:a, -sample_fmt."
)


def _output_data(cell, job) -> list[tuple[str, str]]:
    if cell.output_cleared:
        return []
    if cell.error:
        return [(cell.error, _OUTPUT_ERROR)]
    if job is None:
        return []
    lines: list[tuple[str, str]] = []
    status = job.message or job.status
    if job.running:
        if job.op == "remux":
            pct = int((job.progress or 0) * 100)
            status = f"Running · {pct}%"
        else:
            status = "Running · engine 0.9.9 reports no progress or cancel"
    elif job.status == "completed":
        status = f"Completed · {fmt_bytes(job.output_size)}"
    elif job.status == "failed":
        status = "Failed"
    elif job.status == "cancelled":
        status = "Cancelled"
    elif job.status == "interrupted":
        status = "Interrupted"
    status_color = (
        _OUTPUT_OK
        if job.status == "completed"
        else _OUTPUT_ERROR
        if job.status in ("failed", "interrupted")
        else None
    )
    lines.append((status, status_color))
    if job.running and job.op == "remux":
        lines.append((f"progress {int((job.progress or 0) * 100)}%", None))
    lines.extend((warning, _OUTPUT_WARN) for warning in job.warnings)
    if job.error:
        lines.append((job.error, _OUTPUT_ERROR))
    return lines


def _output_panel(controller, cell, job) -> ft.Control:
    page = controller.page
    data = _output_data(cell, job)
    if not data and not (job is not None and job.running):
        return ft.Container(height=0)
    text_controls = [
        ft.Text(
            text,
            font_family=theme.MONO_FONT,
            size=tokens.FONT_XXS,
            color=color or theme.LOG_INK,
            selectable=True,
        )
        for text, color in data
    ]
    height = min(
        max(len(text_controls) * tokens.OUTPUT_LINE_HEIGHT + 16, tokens.OUTPUT_MIN_HEIGHT),
        tokens.OUTPUT_MAX_HEIGHT,
    )
    progress = ft.Container()
    if job is not None and job.running and job.op == "remux":
        progress = ft.ProgressBar(
            value=job.progress,
            color=theme.primary(page),
            bgcolor=ft.Colors.with_opacity(0.15, theme.text(page)),
        )
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            "OUTPUT",
                            size=tokens.FONT_XXS,
                            color=ft.Colors.with_opacity(tokens.OPACITY_DIM, theme.text(page)),
                            weight=ft.FontWeight.W_600,
                        ),
                        ft.Container(expand=True),
                        ft.IconButton(
                            ft.Icons.COPY_ALL_ROUNDED,
                            icon_size=tokens.ICON_SM,
                            tooltip="Copy output",
                            on_click=lambda _event: page.run_task(
                                controller.copy_console_output, cell.id
                            ),
                        ),
                        ft.IconButton(
                            ft.Icons.CLEAR_ALL_ROUNDED,
                            icon_size=tokens.ICON_SM,
                            tooltip="Clear output",
                            on_click=lambda _event: controller.clear_console_output(cell.id),
                        ),
                    ],
                    spacing=0,
                ),
                ft.ListView(
                    controls=text_controls,
                    spacing=tokens.SPACE_XXS,
                    auto_scroll=True,
                    height=height,
                ),
                progress,
            ],
            spacing=tokens.SPACE_XXS,
        ),
        padding=tokens.SPACE_SM,
        bgcolor=theme.TERMINAL_BG_DARK,
        border=ft.OutlineInputBorder(border_radius=tokens.RADIUS_SM),
        width=float("inf"),
    )


def _cell(controller, cell) -> ft.Control:
    page = controller.page
    job = next((item for item in controller.state.jobs if item.id == cell.job_id), None)
    active = controller.state.console_active_id == cell.id

    editor = ft.TextField(
        value=cell.source,
        multiline=True,
        min_lines=1,
        max_lines=10,
        text_style=ft.TextStyle(font_family=theme.MONO_FONT, size=tokens.FONT_SM),
        border=ft.OutlineInputBorder(
            border_radius=tokens.RADIUS_SM,
            side=ft.BorderSide(0, ft.Colors.TRANSPARENT),
        ),
        bgcolor=ft.Colors.TRANSPARENT,
        hint_text="ffmpeg -i input.mp4 -c:v h264 -c:a aac output.mp4",
        content_padding=tokens.SPACE_SM,
        on_change=lambda event: controller.update_console_source(
            cell.id, event.control.value or ""
        ),
        on_focus=lambda _event: controller.set_console_editing(cell.id, True),
        on_blur=lambda _event: controller.set_console_editing(cell.id, False),
    )

    run_controls: list[ft.Control] = []
    if job is not None and job.running:
        run_controls.append(
            ft.ProgressRing(
                width=tokens.ICON_SM,
                height=tokens.ICON_SM,
                stroke_width=2,
                color=theme.primary(page),
            )
        )
        if job.cancellable:
            run_controls.append(
                ft.IconButton(
                    ft.Icons.STOP_ROUNDED,
                    icon_size=tokens.ICON_SM,
                    icon_color=theme.warn(page),
                    tooltip="Cancel remux",
                    on_click=lambda _event: controller.cancel_job(job.id),
                )
            )
    else:
        run_controls.append(
            ft.IconButton(
                ft.Icons.PLAY_ARROW_ROUNDED,
                icon_size=tokens.ICON_MD,
                icon_color=theme.ok(page),
                tooltip="Plan command (Ctrl+Enter)",
                on_click=lambda _event: controller.plan_console_cell(cell.id),
            )
        )

    action_row = ft.Row(
        controls=[
            *run_controls,
            ft.Container(expand=True),
            ft.IconButton(
                ft.Icons.COPY_ROUNDED,
                icon_size=tokens.ICON_SM,
                tooltip="Copy command",
                on_click=lambda _event: page.run_task(controller.copy_console_command, cell.id),
            ),
            ft.IconButton(
                ft.Icons.CLEAR_ALL_ROUNDED,
                icon_size=tokens.ICON_SM,
                tooltip="Clear output",
                on_click=lambda _event: controller.clear_console_output(cell.id),
            ),
            ft.IconButton(
                ft.Icons.DELETE_OUTLINE_ROUNDED,
                icon_size=tokens.ICON_SM,
                icon_color=theme.warn(page),
                tooltip="Delete cell",
                on_click=lambda _event: controller.delete_console_cell(cell.id),
            ),
        ],
        spacing=0,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    plan_card = ft.Container()
    if cell.plan_summary and not (job is not None and job.running):
        plan_card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "PLAN",
                        size=tokens.FONT_XXS,
                        weight=ft.FontWeight.BOLD,
                        color=theme.primary(page),
                    ),
                    ft.Text(
                        cell.plan_summary,
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                        selectable=True,
                    ),
                    ft.Row(
                        controls=[
                            ft.FilledButton(
                                "Run plan",
                                icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                on_click=lambda _event: controller.start_console_plan(cell.id),
                            ),
                            ft.TextButton(
                                "Discard",
                                on_click=lambda _event: controller.discard_console_plan(cell.id),
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_XS,
            ),
            padding=tokens.SPACE_SM,
            bgcolor=ft.Colors.with_opacity(tokens.OPACITY_TINT, theme.primary(page)),
            border=ft.Border.all(
                tokens.HAIRLINE,
                ft.Colors.with_opacity(tokens.OPACITY_BORDER, theme.primary(page)),
            ),
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Container(
                    content=ft.Column(
                        controls=[editor, action_row],
                        spacing=0,
                    ),
                    border=ft.OutlineInputBorder(border_radius=tokens.RADIUS_SM),
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_WHISPER, theme.text(page)),
                ),
                plan_card,
                ft.Container(
                    content=_output_panel(controller, cell, job),
                    padding=ft.Padding(0, tokens.SPACE_XS, 0, 0),
                ),
            ],
            spacing=tokens.SPACE_XS,
        ),
        padding=tokens.SPACE_SM,
        border=ft.Border(
            left=ft.BorderSide(
                tokens.BORDER_WIDTH_EMPHASIS * 2,
                theme.primary(page) if active else theme.border(page),
            )
        ),
        margin=ft.Margin(0, 0, 0, tokens.SPACE_SM),
    )


def build_console(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    controls: list[ft.Control] = [
        ft.Row(
            controls=[
                ft.Text(
                    "One FFmpeg command per cell. Plan, review, run.",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                    expand=True,
                ),
                ft.FilledButton(
                    "New cell",
                    icon=ft.Icons.ADD_ROUNDED,
                    on_click=lambda _event: controller.add_console_cell(),
                ),
            ],
        ),
        *[_cell(controller, cell) for cell in st.console_cells],
        ft.Row(
            controls=[
                ft.OutlinedButton(
                    "New command cell",
                    icon=ft.Icons.ADD_ROUNDED,
                    on_click=lambda _event: controller.add_console_cell(),
                ),
                ft.TextButton(
                    "Help & commands",
                    icon=ft.Icons.HELP_OUTLINE_ROUNDED,
                    on_click=lambda _event: controller.open_help(),
                ),
            ],
            spacing=tokens.SPACE_SM,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        ft.Text(
            _HELP,
            size=tokens.FONT_XXS,
            color=theme.text_dim(page),
            selectable=True,
        ),
    ]
    return ft.Container(
        content=ft.Column(
            controls=[
                *controls,
                ft.Container(height=tokens.NAV_BAR_CLEARANCE),
            ],
            spacing=tokens.SPACE_SM,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
        padding=ft.Padding.only(
            left=tokens.SCREEN_PADDING,
            right=tokens.SCREEN_PADDING,
            top=tokens.SCREEN_PADDING,
        ),
        expand=True,
    )
