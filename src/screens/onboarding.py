"""First-run onboarding and terms gate."""

from __future__ import annotations

import flet as ft

from core import theme, tokens
from core.assets import app_icon_svg
from core.constants import (
    APP_NAME,
    DISCLAIMER,
    PRIVACY_POLICY_URL,
    TERMS_OF_SERVICE_URL,
)


def build_onboarding(controller) -> ft.Control:
    page = controller.page
    accepted = ft.Checkbox(
        value=False,
        label="I accept the Privacy Policy and Terms of Service.",
        label_style=ft.TextStyle(size=tokens.FONT_XS, color=theme.text_dim(page)),
    )

    def enter(_e=None) -> None:
        if not accepted.value:
            controller.show_snack("Accept the Privacy Policy and Terms to continue")
            return
        controller.complete_onboarding()

    points = (
        (ft.Icons.MEMORY, "In-process engine", "Remade FFmpeg runs inside the app through PyO3."),
        (
            ft.Icons.LOCK_OUTLINE,
            "Local by design",
            "Media never leaves the device; no upload, no subprocess.",
        ),
        (
            ft.Icons.TUNE_ROUNDED,
            "Direct engine access",
            "Probe, targets, transcode and remux use the same in-process engine.",
        ),
        (
            ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED,
            "Background-ready",
            "Jobs keep a foreground notification; capture asks for camera and "
            "microphone access when you open it.",
        ),
    )
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Image(
                    src=app_icon_svg(),
                    width=tokens.ICON_HERO,
                    height=tokens.ICON_HERO,
                    fit=ft.BoxFit.CONTAIN,
                ),
                ft.Text(
                    APP_NAME,
                    size=tokens.FONT_XXL,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                ),
                ft.Text(
                    "A complete studio for the Remade With Rust engine.",
                    size=tokens.FONT_SM,
                    color=theme.text_dim(page),
                    text_align=ft.TextAlign.CENTER,
                ),
                *[
                    ft.Row(
                        controls=[
                            ft.Icon(icon, size=tokens.ICON_MD, color=theme.primary(page)),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        title,
                                        size=tokens.FONT_SM,
                                        weight=ft.FontWeight.BOLD,
                                        color=theme.text(page),
                                    ),
                                    ft.Text(body, size=tokens.FONT_XS, color=theme.text_dim(page)),
                                ],
                                spacing=0,
                                expand=True,
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    )
                    for icon, title, body in points
                ],
                ft.Text(DISCLAIMER, size=tokens.FONT_XS, color=theme.text_dim(page)),
                accepted,
                ft.Row(
                    controls=[
                        ft.TextButton(
                            "Privacy Policy",
                            on_click=lambda _e: page.run_task(
                                controller.launch_url, PRIVACY_POLICY_URL
                            ),
                        ),
                        ft.TextButton(
                            "Terms of Service",
                            on_click=lambda _e: page.run_task(
                                controller.launch_url, TERMS_OF_SERVICE_URL
                            ),
                        ),
                    ],
                    spacing=tokens.SPACE_XS,
                    alignment=ft.MainAxisAlignment.CENTER,
                    wrap=True,
                ),
                ft.FilledButton(
                    "Enter the studio",
                    icon=ft.Icons.ARROW_FORWARD_ROUNDED,
                    height=tokens.CONTROL_LG,
                    on_click=enter,
                ),
            ],
            spacing=tokens.SPACE_MD,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
        padding=tokens.SPACE_XL,
        expand=True,
        alignment=ft.Alignment.CENTER,
    )
