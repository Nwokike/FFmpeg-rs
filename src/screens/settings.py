"""Settings: appearance, storage, ads, advanced and about."""

from __future__ import annotations

import flet as ft

from components.ui import (
    card,
    divider,
    fmt_bytes,
    icon_tile,
    screen,
    section_header,
)
from core import theme, tokens
from core.assets import app_icon_svg
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    CONTACT_EMAIL,
    GITHUB_REPO,
    KIRI_APPS_URL,
    PLAY_STORE,
    PRIVACY_POLICY_URL,
    TERMS_OF_SERVICE_URL,
)
from core.storage_paths import cache_dir, data_dir, human_size, outputs_dir
from screens.license_view import show_licenses


def _row(
    page: ft.Page,
    icon,
    title: str,
    subtitle: str,
    *,
    on_click=None,
    trailing: ft.Control | None = None,
    color: str | None = None,
) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            controls=[
                icon_tile(page, icon, color=color),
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
                trailing
                if trailing is not None
                else (
                    ft.Icon(
                        ft.Icons.CHEVRON_RIGHT_ROUNDED,
                        size=tokens.ICON_SM,
                        color=theme.text_faint(page),
                    )
                    if on_click is not None
                    else ft.Container()
                ),
            ],
            spacing=tokens.SPACE_MD,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(vertical=tokens.SPACE_SM),
        ink=on_click is not None,
        on_click=on_click,
    )


def _theme_choice(
    page: ft.Page, mode: str, label: str, icon, current: str, on_select
) -> ft.Control:
    selected = current == mode
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(
                    icon,
                    size=tokens.ICON_MD,
                    color=theme.primary(page) if selected else theme.text_dim(page),
                ),
                ft.Text(
                    label,
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.W_600 if selected else ft.FontWeight.W_400,
                    color=theme.text(page),
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=tokens.SPACE_XS,
            tight=True,
        ),
        expand=True,
        padding=ft.Padding.symmetric(vertical=tokens.SPACE_SM),
        border_radius=tokens.RADIUS_MD,
        border=ft.Border.all(
            tokens.BORDER_WIDTH_EMPHASIS if selected else tokens.HAIRLINE,
            theme.primary(page) if selected else theme.border(page),
        ),
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page))
        if selected
        else theme.surface_alt(page),
        ink=True,
        on_click=lambda _e: on_select(mode),
    )


def build_settings(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    outputs_size = human_size(outputs_dir())
    cache_size = human_size(cache_dir())

    def confirm_clear_cache(_event=None) -> None:
        def clear(_event2=None) -> None:
            page.pop_dialog()
            controller.clear_cache()

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Clear cached files?"),
                content=ft.Text(
                    "Removes posters, picked-file copies, captures and temporary files. "
                    "Your saved outputs in app storage are not touched."
                ),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda _e: page.pop_dialog()),
                    ft.FilledButton("Clear cache", on_click=clear),
                ],
            )
        )

    def confirm_clear_history(_event=None) -> None:
        def clear(_event2=None) -> None:
            page.pop_dialog()
            controller.clear_finished()

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Clear finished history?"),
                content=ft.Text(
                    "Removes finished jobs from History. Output files stay in app storage."
                ),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda _e: page.pop_dialog()),
                    ft.FilledButton("Clear history", on_click=clear),
                ],
            )
        )

    ads = controller.ads
    ad_rows = [
        ft.Row(
            controls=[
                ft.Text(key, size=tokens.FONT_XXS, color=theme.text_dim(page), width=150),
                ft.Text(
                    str(value),
                    size=tokens.FONT_XXS,
                    color=theme.danger(page) if "error" in key.lower() else theme.text(page),
                    expand=True,
                    selectable=True,
                ),
            ],
            spacing=tokens.SPACE_SM,
        )
        for key, value in getattr(ads, "diagnostics", lambda: [])()
    ]

    theme_row = ft.Row(
        controls=[
            _theme_choice(
                page,
                "light",
                "Light",
                ft.Icons.LIGHT_MODE_ROUNDED,
                st.theme_mode,
                controller.set_theme_mode,
            ),
            _theme_choice(
                page,
                "system",
                "System",
                ft.Icons.BRIGHTNESS_AUTO_ROUNDED,
                st.theme_mode,
                controller.set_theme_mode,
            ),
            _theme_choice(
                page,
                "dark",
                "Dark",
                ft.Icons.DARK_MODE_ROUNDED,
                st.theme_mode,
                controller.set_theme_mode,
            ),
        ],
        spacing=tokens.SPACE_SM,
    )

    controls = [
        section_header(page, "Settings", "Studio, storage, ads and diagnostics"),
        card(
            page,
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Image(
                                    src=app_icon_svg(),
                                    width=44,
                                    height=44,
                                    fit=ft.BoxFit.CONTAIN,
                                ),
                                width=56,
                                height=56,
                                border_radius=tokens.RADIUS_MD,
                                bgcolor=ft.Colors.with_opacity(
                                    tokens.OPACITY_MEDIUM, theme.primary(page)
                                ),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        APP_NAME,
                                        size=tokens.FONT_LG,
                                        weight=ft.FontWeight.W_700,
                                        color=theme.text(page),
                                    ),
                                    ft.Text(
                                        f"Version {APP_VERSION} · build {APP_BUILD_NUMBER} · "
                                        f"engine {st.engine_version}",
                                        size=tokens.FONT_XXS,
                                        color=theme.text_dim(page),
                                    ),
                                    ft.Text(
                                        f"{st.codec_count} codecs · {st.format_count} containers",
                                        size=tokens.FONT_XXS,
                                        color=theme.text_faint(page),
                                    ),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Text(
                                    "Update" if st.update_available else "Current",
                                    size=tokens.FONT_XXS,
                                    weight=ft.FontWeight.W_700,
                                    color=theme.on_primary(page)
                                    if st.update_available
                                    else theme.text_dim(page),
                                ),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                                border_radius=tokens.RADIUS_PILL,
                                bgcolor=theme.primary(page)
                                if st.update_available
                                else theme.surface_alt(page),
                                ink=st.update_available,
                                on_click=lambda _e: controller.open_update_dialog(),
                            ),
                        ],
                        spacing=tokens.SPACE_MD,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
        ),
        ft.Text(
            "APPEARANCE",
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_700,
            color=theme.text_faint(page),
        ),
        card(page, theme_row),
        ft.Text(
            "ADS & PRIVACY",
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_700,
            color=theme.text_faint(page),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    _row(
                        page,
                        ft.Icons.PRIVACY_TIP_ROUNDED,
                        "Ad privacy options",
                        "Google UMP controls personalized ads",
                        on_click=lambda _e: page.run_task(controller.show_privacy_options),
                    ),
                    divider(page),
                    *ad_rows,
                    ft.Text(
                        "Ads are only requested on Android. Desktop builds never show them. "
                        "Errors above are the exact AdMob response.",
                        size=tokens.FONT_XXS,
                        color=theme.text_faint(page),
                    ),
                ],
                spacing=tokens.SPACE_XS,
            ),
        ),
        ft.Text(
            "STORAGE & JOBS",
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_700,
            color=theme.text_faint(page),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    _row(
                        page,
                        ft.Icons.FOLDER_SPECIAL_ROUNDED,
                        "Saved outputs",
                        f"{fmt_bytes(outputs_size)} in app storage",
                        on_click=lambda _e: controller.select_tab(1),
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.CLEANING_SERVICES_ROUNDED,
                        "Preview cache",
                        f"{fmt_bytes(cache_size)} · posters, picks and captures",
                        on_click=confirm_clear_cache,
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.HISTORY_ROUNDED,
                        "History",
                        f"{len(st.jobs)} job(s) · clear finished entries",
                        on_click=confirm_clear_history,
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED,
                        "Job notifications",
                        "Foreground progress, cancel and completion",
                        on_click=lambda _e: page.run_task(controller.open_notification_settings),
                    ),
                ],
                spacing=0,
            ),
        ),
        ft.Text(
            "STUDIO",
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_700,
            color=theme.text_faint(page),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    _row(
                        page,
                        ft.Icons.TUNE_ROUNDED,
                        "Advanced",
                        "Console, catalog, targets, engine self-test",
                        on_click=lambda _e: controller.navigate("advanced"),
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.HELP_OUTLINE_ROUNDED,
                        "Help & shortcuts",
                        "Tool guides, engine limits and troubleshooting",
                        on_click=lambda _e: controller.open_help(),
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.SYSTEM_UPDATE_ROUNDED,
                        "Check for updates",
                        "Read the release feed from GitHub",
                        on_click=lambda _e: page.run_task(controller.check_updates_now),
                    ),
                ],
                spacing=0,
            ),
        ),
        ft.Text(
            "ABOUT",
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_700,
            color=theme.text_faint(page),
        ),
        card(
            page,
            ft.Column(
                controls=[
                    _row(
                        page,
                        ft.Icons.DESCRIPTION_OUTLINED,
                        "Open-source licenses",
                        "Engine, Flet and every bundled component",
                        on_click=lambda _e: show_licenses(page),
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.CODE_ROUNDED,
                        "Source & releases",
                        GITHUB_REPO,
                        on_click=lambda _e: page.run_task(controller.launch_url, GITHUB_REPO),
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.BUG_REPORT_OUTLINED,
                        "Report a problem",
                        "Copies diagnostics, then opens the issue tracker",
                        on_click=lambda _e: page.run_task(controller.report_problem),
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.MAIL_OUTLINE_ROUNDED,
                        "Contact",
                        CONTACT_EMAIL,
                        on_click=lambda _e: page.run_task(
                            controller.launch_url, f"mailto:{CONTACT_EMAIL}"
                        ),
                    ),
                    divider(page),
                    _row(
                        page,
                        ft.Icons.STAR_OUTLINE_ROUNDED,
                        "Rate the app",
                        "Open the Play Store listing"
                        if "android" in str(getattr(page, "platform", "")).lower()
                        else "Open the project",
                        on_click=lambda _e: page.run_task(
                            controller.launch_url,
                            PLAY_STORE
                            if "android" in str(getattr(page, "platform", "")).lower()
                            else GITHUB_REPO,
                        ),
                    ),
                ],
                spacing=0,
            ),
        ),
        ft.Row(
            controls=[
                ft.TextButton(
                    "Privacy Policy",
                    on_click=lambda _e: page.run_task(controller.launch_url, PRIVACY_POLICY_URL),
                ),
                ft.TextButton(
                    "Terms",
                    on_click=lambda _e: page.run_task(controller.launch_url, TERMS_OF_SERVICE_URL),
                ),
                ft.TextButton(
                    "More apps",
                    on_click=lambda _e: page.run_task(controller.launch_url, KIRI_APPS_URL),
                ),
            ],
            wrap=True,
            spacing=tokens.SPACE_XS,
        ),
        ft.Text(
            "Remade FFmpeg is an independent, unofficial front-end. "
            "FFmpeg is a trademark of Fabrice Bellard. See the licenses for details.",
            size=tokens.FONT_XXS,
            color=theme.text_faint(page),
        ),
        ft.Text(
            f"Data: {data_dir()}",
            size=tokens.FONT_XXS,
            color=theme.text_faint(page),
            selectable=True,
        ),
    ]
    return screen(page, controls)
