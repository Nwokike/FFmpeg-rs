"""Jobs sheet: active queue and recent results."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import divider, fmt_bytes, icon_tile
from core import theme, tokens


def _job_card(controller, job, on_close) -> ft.Control:
    page = controller.page
    facts: list[ft.Control] = [
        ft.Text(
            f"{job.title} · {Path(job.input_path).name}",
            size=tokens.FONT_SM,
            weight=ft.FontWeight.W_600,
            color=theme.text(page),
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
            expand=True,
        ),
        ft.Text(
            job.status.capitalize(),
            size=tokens.FONT_XXS,
            color=theme.ok(page)
            if job.status == "completed"
            else theme.danger(page)
            if job.status in ("failed", "interrupted")
            else theme.text_dim(page),
        ),
    ]
    controls: list[ft.Control] = [
        ft.Row(controls=facts, spacing=tokens.SPACE_SM),
        ft.Text(
            Path(job.output_path).name,
            size=tokens.FONT_XXS,
            color=theme.text_dim(page),
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
    ]
    if job.running:
        if job.progress is not None:
            controls.append(
                ft.ProgressBar(
                    value=job.progress,
                    height=4,
                    color=theme.primary(page),
                    bgcolor=ft.Colors.with_opacity(0.12, theme.primary(page)),
                )
            )
        else:
            controls.append(
                ft.Text(
                    "Working… the engine cannot report a percentage for this transcode",
                    size=tokens.FONT_XXS,
                    color=theme.text_dim(page),
                )
            )
    if job.error:
        controls.append(
            ft.Text(job.error, size=tokens.FONT_XXS, color=theme.danger(page), selectable=True)
        )
    controls.extend(
        ft.Text(f"• {warning}", size=tokens.FONT_XXS, color=theme.warn(page))
        for warning in job.warnings[:3]
    )
    if job.status == "completed":
        row: list[ft.Control] = [
            ft.Text(
                fmt_bytes(job.output_size),
                size=tokens.FONT_XXS,
                color=theme.text_dim(page),
            ),
            ft.Container(expand=True),
            ft.TextButton(
                "View",
                icon=ft.Icons.VISIBILITY_OUTLINED,
                on_click=lambda _e: (on_close(), controller.open_result(job)),
            ),
        ]
        controls.append(ft.Row(controls=row, spacing=tokens.SPACE_SM))
    elif job.cancellable:
        controls.append(
            ft.TextButton(
                "Cancel",
                icon=ft.Icons.CLOSE_ROUNDED,
                on_click=lambda _e: (controller.cancel_job(job.id), on_close()),
            )
        )
    return ft.Container(
        content=ft.Column(controls=controls, spacing=tokens.SPACE_XS),
        padding=tokens.SPACE_MD,
        border_radius=tokens.RADIUS_MD,
        bgcolor=theme.surface_alt(page),
        border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
    )


def show_jobs(controller) -> None:
    page = controller.page

    def close(_event=None) -> None:
        try:
            page.pop_dialog()
        except Exception:
            pass

    active = [job for job in controller.state.jobs if not job.finished]
    finished = [job for job in controller.state.jobs if job.finished][:12]
    controls: list[ft.Control] = [
        ft.Row(
            controls=[
                icon_tile(page, ft.Icons.BOLT_ROUNDED),
                ft.Column(
                    controls=[
                        ft.Text(
                            "Jobs",
                            size=tokens.FONT_XL,
                            weight=ft.FontWeight.W_700,
                            color=theme.text(page),
                        ),
                        ft.Text(
                            f"{len(active)} active · {len(controller.state.jobs)} total",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                        ),
                    ],
                    spacing=0,
                    expand=True,
                ),
                ft.IconButton(
                    icon=ft.Icons.REFRESH_ROUNDED,
                    tooltip="Refresh",
                    on_click=lambda _e: (close(), controller.open_jobs()),
                ),
            ],
            spacing=tokens.SPACE_MD,
        ),
    ]
    if active:
        controls.append(
            ft.Text(
                "RUNNING & QUEUED",
                size=tokens.FONT_XXS,
                weight=ft.FontWeight.W_700,
                color=theme.text_faint(page),
            )
        )
        controls.extend(_job_card(controller, job, close) for job in active)
    if finished:
        controls.append(
            ft.Text(
                "RECENT",
                size=tokens.FONT_XXS,
                weight=ft.FontWeight.W_700,
                color=theme.text_faint(page),
            )
        )
        controls.extend(_job_card(controller, job, close) for job in finished)
    if not active and not finished:
        controls.append(
            ft.Text(
                "No jobs yet. Convert, compress or trim something and it will appear here.",
                size=tokens.FONT_SM,
                color=theme.text_dim(page),
            )
        )
    controls.extend(
        [
            divider(page),
            ft.Row(
                controls=[
                    ft.TextButton("Close", on_click=close),
                    ft.Container(expand=True),
                    ft.TextButton(
                        "Clear finished",
                        icon=ft.Icons.DELETE_SWEEP_ROUNDED,
                        on_click=lambda _e: (controller.clear_finished(), close()),
                    ),
                ]
            ),
        ]
    )
    content = ft.Column(
        controls=controls,
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        tight=True,
    )
    if (page.width or 400) >= 640:
        page.show_dialog(
            ft.AlertDialog(
                content=ft.Container(content=content, width=560, height=560),
                actions=[],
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
                    height=min(620, (page.height or 800) * 0.78),
                ),
                show_drag_handle=True,
                scrollable=True,
            )
        )
