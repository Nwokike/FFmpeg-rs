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
                ft.Text(job.status, size=tokens.FONT_XS, color=theme.text_dim(page)),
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
    if job.status == "failed" and job.error:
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
                ft.Text(
                    "Queue",
                    size=tokens.FONT_LG,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                ),
                ft.Container(expand=True),
                ft.TextButton(
                    "Clear finished",
                    on_click=lambda _e: _clear(controller),
                ),
            ]
        ),
        section(page, "Serial engine jobs"),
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
    controller.state.jobs = [job for job in controller.state.jobs if not job.finished]
    controller.render()
