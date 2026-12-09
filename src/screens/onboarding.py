"""First-run onboarding: three value props and a terms gate."""

from __future__ import annotations

import flet as ft

from core import theme, tokens
from core.assets import app_icon_svg
from core.constants import APP_NAME, DISCLAIMER, PRIVACY_POLICY_URL, TERMS_OF_SERVICE_URL

_SLIDES = (
    (
        ft.Icons.AUTO_AWESOME_ROUNDED,
        "A real studio, not a settings screen",
        "Bring in a video, audio file or photo and see it immediately. "
        "Convert, compress, trim, filter, extract and remux with the engine on this device.",
        theme.ACCENT_BLUE,
    ),
    (
        ft.Icons.BOLT_ROUNDED,
        "Fast, local and honest",
        "The Rust engine probes every file and reports exactly what it can write. "
        "Remux shows real progress; transcode never fakes a percentage.",
        theme.ACCENT_AMBER,
    ),
    (
        ft.Icons.LOCK_OUTLINE_ROUNDED,
        "Private by design",
        "Nothing is uploaded and no subprocess is used. Your media and results stay "
        "on this device until you choose to share them.",
        theme.ACCENT_CYAN,
    ),
)


def build_onboarding(controller) -> ft.Control:
    page = controller.page
    accepted = ft.Checkbox(
        value=False,
        label="I accept the Privacy Policy and Terms of Service.",
        label_style=ft.TextStyle(size=tokens.FONT_XXS, color=theme.text_dim(page)),
    )
    state = {"step": 0}
    host = ft.Column(spacing=tokens.SPACE_LG, expand=True)
    dots_host = ft.Row(spacing=6, alignment=ft.MainAxisAlignment.CENTER)
    back_button = ft.TextButton("Back", visible=False)
    next_button = ft.FilledButton("Next", icon=ft.Icons.ARROW_FORWARD_ROUNDED)
    enter_button = ft.FilledButton(
        "Enter the studio",
        icon=ft.Icons.ARROW_FORWARD_ROUNDED,
        visible=False,
        height=tokens.BUTTON_H,
        on_click=lambda _e: enter(),
    )

    def render() -> None:
        step = state["step"]
        icon, title, body, color = _SLIDES[step]
        host.controls = [
            ft.Container(
                content=ft.Icon(icon, size=44, color=color),
                width=84,
                height=84,
                border_radius=tokens.RADIUS_2XL,
                bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, color),
                alignment=ft.Alignment.CENTER,
            ),
            ft.Text(
                title,
                size=tokens.FONT_3XL,
                weight=ft.FontWeight.W_700,
                color=theme.text(page),
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                body,
                size=tokens.FONT_MD,
                color=theme.text_dim(page),
                text_align=ft.TextAlign.CENTER,
            ),
        ]
        if step == len(_SLIDES) - 1:
            host.controls.extend(
                [
                    ft.Container(height=tokens.SPACE_SM),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    "Before you start",
                                    size=tokens.FONT_SM,
                                    weight=ft.FontWeight.W_600,
                                    color=theme.text(page),
                                ),
                                ft.Text(
                                    DISCLAIMER,
                                    size=tokens.FONT_XXS,
                                    color=theme.text_dim(page),
                                ),
                                ft.Row(
                                    controls=[
                                        ft.TextButton(
                                            "Privacy Policy",
                                            on_click=lambda _e: page.run_task(
                                                controller.launch_url,
                                                PRIVACY_POLICY_URL,
                                            ),
                                        ),
                                        ft.TextButton(
                                            "Terms",
                                            on_click=lambda _e: page.run_task(
                                                controller.launch_url,
                                                TERMS_OF_SERVICE_URL,
                                            ),
                                        ),
                                    ],
                                    spacing=tokens.SPACE_XS,
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                                accepted,
                            ],
                            spacing=tokens.SPACE_SM,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=tokens.SPACE_LG,
                        border_radius=tokens.RADIUS_LG,
                        bgcolor=theme.surface_card(page),
                        border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
                    ),
                ]
            )
        dots_host.controls = [
            ft.Container(
                width=22 if index == step else 8,
                height=8,
                border_radius=4,
                bgcolor=theme.primary(page) if index == step else theme.border(page),
                animate=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
                on_click=lambda _e, i=index: go(i),
            )
            for index in range(len(_SLIDES))
        ]
        back_button.visible = step > 0
        next_button.visible = step < len(_SLIDES) - 1
        enter_button.visible = step == len(_SLIDES) - 1
        try:
            host.update()
            dots_host.update()
            back_button.update()
            next_button.update()
            enter_button.update()
        except Exception:
            pass

    def go(step: int) -> None:
        state["step"] = max(0, min(len(_SLIDES) - 1, step))
        render()

    def next_step(_e=None) -> None:
        go(state["step"] + 1)

    def enter() -> None:
        if not accepted.value:
            controller.show_snack("Accept the Privacy Policy and Terms to continue")
            return
        controller.complete_onboarding()

    back_button.on_click = lambda _e: go(state["step"] - 1)
    next_button.on_click = next_step
    render()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Image(
                            src=app_icon_svg(),
                            width=34,
                            height=34,
                            fit=ft.BoxFit.CONTAIN,
                        ),
                        ft.Text(
                            APP_NAME,
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_700,
                            color=theme.text(page),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Container(expand=True),
                host,
                ft.Container(expand=True),
                dots_host,
                ft.Row(
                    controls=[
                        back_button,
                        ft.Container(expand=True),
                        next_button,
                        enter_button,
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=tokens.SPACE_LG,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_2XL, vertical=tokens.SPACE_2XL),
        gradient=theme.hero_gradient(page),
        expand=True,
    )
