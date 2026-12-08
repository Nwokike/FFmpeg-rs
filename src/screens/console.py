"""Console: notebook-style FFmpeg command cells over the engine."""

from __future__ import annotations

import flet as ft

from components.ui import card, section
from core import theme, tokens
from services.command_parser import CommandError, parse_command

_HELP = (
    "Supported: -i, -c / -c:v / -c:a / -c:s, -map, -vn/-an/-sn/-dn, "
    "-ss, -t, -to, -r, -frames:v, -s, -pix_fmt, -vf, -af, "
    "-filter_complex (overlay), -metadata, -movflags, -map_chapters, -f, -y."
)


def _cell(controller, cell: dict) -> ft.Control:
    page = controller.page
    job = next((item for item in controller.state.jobs if item.id == cell.get("job_id")), None)
    lines: list[ft.Control] = [
        ft.Text(
            f"$ {cell['command']}",
            size=tokens.FONT_SM,
            color=theme.text(page),
            selectable=True,
        )
    ]
    if cell.get("plan"):
        lines.append(
            ft.Text(
                cell["plan"],
                size=tokens.FONT_XS,
                color=theme.primary(page),
                selectable=True,
            )
        )
    if cell.get("error"):
        lines.append(
            ft.Text(cell["error"], size=tokens.FONT_XS, color=theme.warn(page), selectable=True)
        )
    if job is not None:
        lines.append(
            ft.Text(
                job.message
                + (f" · {int((job.progress or 0) * 100)}%" if job.progress is not None else ""),
                size=tokens.FONT_XS,
                color=theme.ok(page) if job.status == "completed" else theme.text_dim(page),
            )
        )
        lines.extend(
            ft.Text(warning, size=tokens.FONT_XS, color=theme.warn(page))
            for warning in job.warnings
        )
        if job.error:
            lines.append(ft.Text(job.error, size=tokens.FONT_XS, color=theme.warn(page)))
    return card(
        page,
        ft.Column(controls=lines, spacing=tokens.SPACE_XS),
        padding=tokens.SPACE_SM,
    )


def build_console(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    command = ft.TextField(
        hint_text="ffmpeg -i input.mp4 -c:v h264 -c:a aac output.mp4",
        dense=True,
        text_size=tokens.FONT_SM,
        border_radius=tokens.RADIUS_SM,
        expand=True,
    )
    status = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    def submit(_e=None) -> None:
        text = (command.value or "").strip()
        if not text:
            return
        cell = {"command": text, "plan": "", "error": "", "job_id": None}
        try:
            plan = parse_command(text, engine=controller.engine)
        except (CommandError, Exception) as exc:
            cell["error"] = str(exc)
            st.console_cells.append(cell)
            st.pending_plan = None
            controller.render()
            return
        cell["plan"] = f"plan → {plan.summary()}"
        for note in plan.notes:
            cell["plan"] += f" · {note}"
        st.console_cells.append(cell)
        st.pending_plan = plan
        command.value = ""
        controller.render()

    pending = st.pending_plan
    pending_card = ft.Container()
    if pending is not None:
        pending_card = card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        "Review plan",
                        size=tokens.FONT_SM,
                        weight=ft.FontWeight.BOLD,
                        color=theme.text(page),
                    ),
                    ft.Text(pending.summary(), size=tokens.FONT_XS, color=theme.text_dim(page)),
                    ft.Row(
                        controls=[
                            ft.FilledButton(
                                "Run plan",
                                icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                on_click=lambda _e: _confirm(controller),
                            ),
                            ft.TextButton(
                                "Discard",
                                on_click=lambda _e: _discard(controller),
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
        )

    cells = [_cell(controller, cell) for cell in st.console_cells[:50]]
    return ft.Column(
        controls=[
            section(
                page,
                "Console",
                "Real FFmpeg syntax mapped to the engine's OutputSpec; unknown flags refuse.",
            ),
            ft.Row(
                controls=[
                    command,
                    ft.FilledButton("Plan", icon=ft.Icons.RULE_ROUNDED, on_click=submit),
                ],
                spacing=tokens.SPACE_SM,
            ),
            ft.Text(_HELP, size=tokens.FONT_XS, color=theme.text_dim(page), selectable=True),
            pending_card,
            *cells,
            status,
            controller.ads.banner("console"),
        ],
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def _confirm(controller) -> None:
    plan = controller.state.pending_plan
    if plan is None:
        return
    controller.start_plan(plan)
    controller.state.pending_plan = None
    controller.render()


def _discard(controller) -> None:
    controller.state.pending_plan = None
    controller.render()
