"""Engine verification screen: import, registry counts and a real transcode."""

from __future__ import annotations

import traceback

import flet as ft

from core import theme, tokens
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    DISCLAIMER,
    ENGINE_VERSION,
)
from screens.license_view import show_licenses
from services.engine_service import EngineInfo, EngineService


def _card(page: ft.Page, label: str, value: str, icon: str) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(icon, size=tokens.ICON_SM, color=theme.primary(page)),
                        ft.Text(
                            label.upper(),
                            size=tokens.FONT_XS,
                            weight=ft.FontWeight.BOLD,
                            color=theme.text_dim(page),
                        ),
                    ],
                    spacing=tokens.SPACE_XS,
                ),
                ft.Text(
                    value,
                    size=tokens.FONT_LG,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                    selectable=True,
                ),
            ],
            spacing=tokens.SPACE_XS,
        ),
        padding=tokens.SPACE_MD,
        border_radius=tokens.RADIUS_MD,
        bgcolor=theme.surface(page),
        border=ft.Border.all(1, theme.border(page)),
        expand=1,
    )


def _facts(page: ft.Page, info: EngineInfo) -> ft.Control:
    rows = [
        ft.Row(
            controls=[
                _card(page, "Engine", info.version, ft.Icons.MEMORY),
                _card(page, "Pinned", info.expected_version, ft.Icons.LOCK_OUTLINE),
            ],
            spacing=tokens.SPACE_SM,
        ),
        ft.Row(
            controls=[
                _card(page, "Codecs", str(info.codecs), ft.Icons.CODE),
                _card(page, "Containers", str(info.formats), ft.Icons.FOLDER_OUTLINED),
            ],
            spacing=tokens.SPACE_SM,
        ),
        ft.Row(
            controls=[
                _card(page, "Python", info.python, ft.Icons.TERMINAL),
                _card(page, "ABI", info.machine, ft.Icons.PHONE_ANDROID),
            ],
            spacing=tokens.SPACE_SM,
        ),
    ]
    return ft.Column(controls=rows, spacing=tokens.SPACE_SM)


def build_verify_screen(page: ft.Page, service: EngineService) -> ft.Control:
    info = service.info()
    log = ft.ListView(
        controls=[],
        spacing=tokens.SPACE_XS,
        expand=True,
        auto_scroll=True,
    )
    status = ft.Text(
        "Engine module loaded" if info.import_error is None else "Engine module failed to import",
        size=tokens.FONT_SM,
        weight=ft.FontWeight.BOLD,
        color=theme.ok(page) if info.import_error is None else theme.warn(page),
    )
    progress = ft.ProgressRing(
        width=tokens.ICON_SM,
        height=tokens.ICON_SM,
        stroke_width=2,
        visible=False,
        color=theme.primary(page),
    )

    def log_line(message: str, kind: str = "info") -> None:
        color = {
            "ok": theme.ok(page),
            "error": theme.warn(page),
            "info": theme.text_dim(page),
        }[kind]
        icon = {
            "ok": ft.Icons.CHECK_CIRCLE,
            "error": ft.Icons.ERROR_OUTLINE,
            "info": ft.Icons.CHEVRON_RIGHT,
        }[kind]
        log.controls.append(
            ft.Row(
                controls=[
                    ft.Icon(icon, size=tokens.ICON_XS, color=color),
                    ft.Text(
                        message,
                        size=tokens.FONT_XS,
                        color=color,
                        selectable=True,
                        expand=True,
                    ),
                ],
                spacing=tokens.SPACE_XS,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
        )

    async def run_test(_event=None) -> None:
        run_button.disabled = True
        progress.visible = True
        status.value = "Running engine self-test..."
        status.color = theme.text_dim(page)
        log.controls.clear()
        page.update()

        try:
            report = await service.run_self_test()
        except Exception:
            log_line("self-test raised an exception", "error")
            for line in traceback.format_exc().splitlines():
                if line.strip():
                    log_line(line, "error")
            status.value = "Self-test failed"
            status.color = theme.warn(page)
        else:
            for step in report.steps:
                log_line(step, "ok")
            for error in report.errors:
                log_line(error, "error")
            if report.passed:
                status.value = "Self-test passed — the engine ran on this device"
                status.color = theme.ok(page)
                log_line(
                    f"verified remade-ffmpeg {info.version} on {info.machine}",
                    "ok",
                )
            else:
                status.value = f"Self-test failed ({len(report.errors)} error(s))"
                status.color = theme.warn(page)
        finally:
            progress.visible = False
            run_button.disabled = info.import_error is not None
            page.update()

    run_button = ft.FilledButton(
        "Run engine self-test",
        icon=ft.Icons.PLAY_ARROW,
        height=tokens.CONTROL_LG,
        disabled=info.import_error is not None,
        on_click=lambda _e: page.run_task(run_test),
    )
    licenses_button = ft.OutlinedButton(
        "Open-source licenses",
        icon=ft.Icons.DESCRIPTION,
        height=tokens.CONTROL_LG,
        on_click=lambda _e: show_licenses(page),
    )

    import_error = ft.Container(
        visible=info.import_error is not None,
        content=ft.Column(
            controls=[
                ft.Text(
                    "The native module did not import. This traceback is the "
                    "whole diagnosis; copy it before closing the app.",
                    size=tokens.FONT_SM,
                    color=theme.warn(page),
                ),
                ft.Text(
                    info.import_error or "",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                    selectable=True,
                ),
            ],
            spacing=tokens.SPACE_SM,
        ),
        padding=tokens.SPACE_MD,
        border_radius=tokens.RADIUS_MD,
        bgcolor=theme.surface_alt(page),
        border=ft.Border.all(1, theme.warn(page)),
    )

    module_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "LOADED MODULE",
                    size=tokens.FONT_XS,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text_dim(page),
                ),
                ft.Text(
                    info.module_file,
                    size=tokens.FONT_XS,
                    color=theme.text(page),
                    selectable=True,
                ),
            ],
            spacing=tokens.SPACE_XS,
        ),
        padding=tokens.SPACE_MD,
        border_radius=tokens.RADIUS_MD,
        bgcolor=theme.surface_alt(page),
        border=ft.Border.all(1, theme.border(page)),
    )

    log_box = ft.Container(
        content=ft.Column(controls=[log], expand=True),
        height=tokens.LOG_HEIGHT,
        padding=tokens.SPACE_SM,
        border_radius=tokens.RADIUS_MD,
        bgcolor=theme.surface_alt(page),
        border=ft.Border.all(1, theme.border(page)),
    )

    return ft.Column(
        controls=[
            ft.Text(
                f"{APP_NAME} {APP_VERSION} · build {APP_BUILD_NUMBER}",
                size=tokens.FONT_SM,
                color=theme.text_dim(page),
            ),
            import_error,
            _facts(page, info),
            module_card,
            ft.Row(
                controls=[progress, status],
                spacing=tokens.SPACE_SM,
            ),
            ft.Row(
                controls=[run_button, licenses_button],
                spacing=tokens.SPACE_SM,
                wrap=True,
                run_spacing=tokens.SPACE_SM,
            ),
            log_box,
            ft.Text(
                f"Expected engine pin: {ENGINE_VERSION}. The self-test writes a "
                "synthetic WAV, probes it, plans targets, transcodes it to FLAC "
                "and probes the result.",
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
            ft.Divider(height=1, color=theme.border(page)),
            ft.Text(
                DISCLAIMER,
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
        ],
        spacing=tokens.SPACE_MD,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
