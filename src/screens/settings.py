"""Settings, engine diagnostics, legal and source links."""

from __future__ import annotations

import platform

import flet as ft

from components.ui import card, section
from core import theme, tokens
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    DISCLAIMER,
    GITHUB_REPO,
    PATENT_NOTICE,
)
from core.storage_paths import cache_dir, data_dir
from screens.license_view import show_licenses


def build_settings(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    self_test_result = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    async def run_self_test(_e=None) -> None:
        self_test_result.value = "Running engine self-test…"
        self_test_result.color = theme.text_dim(page)
        page.update()
        try:
            report = await controller.engine.async_self_test()
        except Exception as exc:
            self_test_result.value = f"Self-test failed: {exc}"
            self_test_result.color = theme.warn(page)
        else:
            state = "passed" if report.passed else "failed"
            details = "; ".join(report.errors) if report.errors else ", ".join(report.steps)
            self_test_result.value = f"Self-test {state}: {details}"
            self_test_result.color = theme.ok(page) if report.passed else theme.warn(page)
        page.update()

    return ft.Column(
        controls=[
            section(page, "Engine"),
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            f"remade-ffmpeg {st.engine_version}",
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.BOLD,
                            color=theme.text(page),
                        ),
                        ft.Text(
                            f"{st.codec_count} codecs · {st.format_count} containers · "
                            f"Python {platform.python_version()} · {platform.machine()}",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                        ),
                        ft.Text(
                            st.engine_error or "PyO3 extension loaded in-process.",
                            size=tokens.FONT_XS,
                            color=theme.warn(page) if st.engine_error else theme.text_dim(page),
                            selectable=True,
                        ),
                        ft.FilledButton(
                            "Run engine self-test",
                            icon=ft.Icons.PLAY_ARROW_ROUNDED,
                            on_click=lambda _e: page.run_task(run_self_test),
                        ),
                        self_test_result,
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
            section(page, "Appearance"),
            card(
                page,
                ft.ListTile(
                    content_padding=0,
                    leading=ft.Icon(ft.Icons.BRIGHTNESS_6_ROUNDED, color=theme.primary(page)),
                    title=ft.Text(f"Theme: {st.theme_mode}", size=tokens.FONT_SM),
                    subtitle=ft.Text(
                        "System → Light → Dark", size=tokens.FONT_XS, color=theme.text_dim(page)
                    ),
                    trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED),
                    on_click=lambda _e: controller.cycle_theme(),
                ),
            ),
            section(page, "Storage"),
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            f"Cache: {cache_dir()}",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                            selectable=True,
                        ),
                        ft.Text(
                            f"Data: {data_dir()}",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                            selectable=True,
                        ),
                    ],
                    spacing=tokens.SPACE_XS,
                ),
            ),
            section(page, "Privacy"),
            card(
                page,
                ft.ListTile(
                    content_padding=0,
                    leading=ft.Icon(ft.Icons.SHIELD_OUTLINED, color=theme.primary(page)),
                    title=ft.Text("Ad privacy options", size=tokens.FONT_SM),
                    subtitle=ft.Text(
                        "Google UMP consent · no ads leave the device without consent",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(page),
                    ),
                    trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED),
                    on_click=lambda _e: page.run_task(controller.ads.show_privacy_options),
                ),
            ),
            section(page, "About and licenses"),
            card(
                page,
                ft.Column(
                    controls=[
                        ft.Text(
                            f"{APP_NAME} v{APP_VERSION} · build {APP_BUILD_NUMBER}",
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.BOLD,
                            color=theme.text(page),
                        ),
                        ft.Text(
                            f"Source: {GITHUB_REPO}",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                            selectable=True,
                        ),
                        ft.Text(DISCLAIMER, size=tokens.FONT_XS, color=theme.text_dim(page)),
                        ft.Text(PATENT_NOTICE, size=tokens.FONT_XS, color=theme.text_dim(page)),
                        ft.FilledButton(
                            "Open-source licenses",
                            icon=ft.Icons.DESCRIPTION,
                            on_click=lambda _e: show_licenses(page),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ),
        ],
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
