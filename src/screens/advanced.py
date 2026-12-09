"""Advanced hub: power tools, self-test and diagnostics."""

from __future__ import annotations

import flet as ft

from components.ui import card, icon_tile, screen, section_header
from core import theme, tokens
from core.constants import ENGINE_UPSTREAM, GITHUB_REPO


def _row(page: ft.Page, icon, title: str, subtitle: str, on_click) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            controls=[
                icon_tile(page, icon),
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=tokens.FONT_SM,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(page),
                        ),
                        ft.Text(
                            subtitle,
                            size=tokens.FONT_XXS,
                            color=theme.text_dim(page),
                            max_lines=2,
                        ),
                    ],
                    spacing=1,
                    expand=True,
                ),
                ft.Icon(
                    ft.Icons.CHEVRON_RIGHT_ROUNDED,
                    size=tokens.ICON_MD,
                    color=theme.text_faint(page),
                ),
            ],
            spacing=tokens.SPACE_MD,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(vertical=tokens.SPACE_SM, horizontal=tokens.SPACE_SM),
        border_radius=tokens.RADIUS_MD,
        ink=True,
        on_click=on_click,
    )


def build_advanced(controller) -> ft.Control:
    page = controller.page
    result = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    async def self_test(_e=None) -> None:
        result.value = "Running engine self-test…"
        result.color = theme.text_dim(page)
        page.update()
        try:
            report = await controller.engine.async_self_test()
            passed = bool(getattr(report, "passed", False))
            details = getattr(report, "errors", None) or getattr(report, "steps", [])
            result.value = f"Self-test {'passed' if passed else 'failed'}: " + (
                "; ".join(map(str, details)) if details else "no details"
            )
            result.color = theme.ok(page) if passed else theme.danger(page)
        except Exception as exc:
            result.value = f"Self-test failed: {exc}"
            result.color = theme.danger(page)
        page.update()

    def limits(_e=None) -> None:
        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Engine 0.9.9 limits"),
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "These are engine capabilities, not app toggles. The app does "
                            "not pretend they exist.",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                        ),
                        ft.Text(
                            "• No concat / join\n"
                            "• No progress or cancel for transcode\n"
                            "• No subtitle burn-in\n"
                            "• No loudness/EQ filters\n"
                            "• No image-sequence input\n"
                            "• No attachments",
                            size=tokens.FONT_SM,
                            color=theme.text(page),
                        ),
                        ft.Text(
                            "Feature requests belong upstream, not in the app.",
                            size=tokens.FONT_XXS,
                            color=theme.text_dim(page),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                    tight=True,
                ),
                actions=[
                    ft.TextButton(
                        "Upstream engine",
                        on_click=lambda _e: page.run_task(controller.launch_url, ENGINE_UPSTREAM),
                    ),
                    ft.TextButton("Close", on_click=lambda _e: page.pop_dialog()),
                ],
            )
        )

    def copy_diagnostics(_e=None) -> None:
        page.run_task(controller.copy_text, controller.diagnostics_text())

    async def report(_e=None) -> None:
        await controller.report_problem()

    controls = [
        section_header(page, "Advanced", "Power tools and engine diagnostics"),
        card(
            page,
            ft.Column(
                controls=[
                    _row(
                        page,
                        ft.Icons.TERMINAL_ROUNDED,
                        "Console",
                        "FFmpeg-style command cells, plans and real output",
                        lambda _e: controller.navigate("console"),
                    ),
                    _row(
                        page,
                        ft.Icons.ANALYTICS_OUTLINED,
                        "Catalog",
                        "Every codec, container, extension and conversion matrix",
                        lambda _e: controller.navigate("catalog"),
                    ),
                    _row(
                        page,
                        ft.Icons.ALT_ROUTE,
                        "Targets",
                        "Every output the engine can plan for this file",
                        lambda _e: controller.navigate("targets"),
                    ),
                ],
                spacing=0,
            ),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        "Engine",
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    ft.Text(
                        f"remade-ffmpeg {controller.state.engine_version} · "
                        f"{controller.state.codec_count} codecs · "
                        f"{controller.state.format_count} containers",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                    ft.Row(
                        controls=[
                            ft.FilledButton(
                                "Run self-test",
                                icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                on_click=lambda _e: page.run_task(self_test),
                            ),
                            ft.TextButton(
                                "Limits",
                                icon=ft.Icons.INFO_OUTLINE_ROUNDED,
                                on_click=limits,
                            ),
                        ],
                        wrap=True,
                        spacing=tokens.SPACE_SM,
                    ),
                    result,
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Text(
                        "Diagnostics",
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(page),
                    ),
                    ft.Text(
                        "Copy the engine, ads and storage facts to paste into an issue.",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                    ft.Row(
                        controls=[
                            ft.OutlinedButton(
                                "Copy diagnostics",
                                icon=ft.Icons.COPY_ROUNDED,
                                on_click=copy_diagnostics,
                            ),
                            ft.TextButton(
                                "Report a problem",
                                icon=ft.Icons.BUG_REPORT_OUTLINED,
                                on_click=lambda _e: page.run_task(report),
                            ),
                            ft.TextButton(
                                "Source code",
                                icon=ft.Icons.CODE_ROUNDED,
                                on_click=lambda _e: page.run_task(
                                    controller.launch_url, GITHUB_REPO
                                ),
                            ),
                        ],
                        wrap=True,
                        spacing=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
    ]
    return screen(page, controls)
