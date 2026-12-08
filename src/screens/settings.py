"""Settings: house cards for appearance, engine, updates, storage and support."""

from __future__ import annotations

import platform

import flet as ft

from components.ui import section
from core import theme, tokens
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    CONTACT_EMAIL,
    DISCLAIMER,
    GITHUB_RELEASES,
    GITHUB_REPO,
    KIRI_APPS_URL,
    PLAY_STORE,
    PRIVACY_POLICY_URL,
    TERMS_OF_SERVICE_URL,
)
from core.storage_paths import cache_dir, data_dir, temp_dir
from screens.license_view import show_licenses

_THEME_CHOICES = (
    ("light", "Light", ft.Icons.LIGHT_MODE_ROUNDED),
    ("system", "System", ft.Icons.BRIGHTNESS_AUTO_ROUNDED),
    ("dark", "Dark", ft.Icons.DARK_MODE_ROUNDED),
)


def _settings_card(page: ft.Page, controls: list[ft.Control]) -> ft.Control:
    return ft.Container(
        content=ft.Column(controls=controls, spacing=0),
        border_radius=tokens.RADIUS_LG,
        bgcolor=theme.surface(page),
        border=ft.Border.all(tokens.HAIRLINE, theme.border(page)),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def _external(page: ft.Page) -> ft.Control:
    return ft.Icon(
        ft.Icons.OPEN_IN_NEW_ROUNDED,
        size=tokens.ICON_XS,
        color=theme.text_dim(page),
    )


def _in_app(page: ft.Page) -> ft.Control:
    return ft.Icon(
        ft.Icons.CHEVRON_RIGHT_ROUNDED,
        size=tokens.ICON_SM,
        color=theme.text_dim(page),
    )


def _setting_row(
    page: ft.Page,
    icon: ft.IconData,
    title: str,
    subtitle: str,
    *,
    value: str | None = None,
    trailing: ft.Control | None = None,
    on_click=None,
    icon_color: str | None = None,
) -> ft.Control:
    tint = icon_color or theme.primary(page)
    tail: list[ft.Control] = []
    if value:
        tail.append(
            ft.Text(
                value,
                size=tokens.FONT_XS,
                color=theme.text(page),
                text_align=ft.TextAlign.RIGHT,
            )
        )
    if trailing is not None:
        tail.append(trailing)
    elif on_click is not None and not value:
        tail.append(_in_app(page))
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Container(
                    content=ft.Icon(icon, size=tokens.ICON_MD, color=tint),
                    width=tokens.CONTROL_MD,
                    height=tokens.CONTROL_MD,
                    border_radius=tokens.RADIUS_SM,
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_500,
                            color=theme.text(page),
                        ),
                        ft.Text(
                            subtitle,
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                        ),
                    ],
                    spacing=tokens.SPACE_XXS,
                    expand=True,
                ),
                *tail,
            ],
            spacing=tokens.SPACE_MD,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding(
            tokens.SPACE_LG,
            tokens.SPACE_MD,
            tokens.SPACE_LG,
            tokens.SPACE_MD,
        ),
        on_click=on_click,
        ink=on_click is not None,
    )


def _divider(page: ft.Page) -> ft.Control:
    return ft.Divider(height=tokens.HAIRLINE, color=theme.border(page))


def _theme_choice(
    page: ft.Page,
    mode: str,
    label: str,
    icon: ft.IconData,
    current: str,
    on_select,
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
                    color=theme.primary(page) if selected else theme.text(page),
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=tokens.SPACE_XS,
            tight=True,
        ),
        expand=True,
        padding=ft.Padding(tokens.SPACE_SM, tokens.SPACE_SM, tokens.SPACE_SM, tokens.SPACE_SM),
        border_radius=tokens.RADIUS_MD,
        border=ft.Border.all(
            tokens.BORDER_WIDTH_EMPHASIS if selected else tokens.HAIRLINE,
            theme.primary(page) if selected else theme.border(page),
        ),
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_TINT, theme.primary(page))
        if selected
        else ft.Colors.with_opacity(tokens.OPACITY_SUBTLE, theme.text(page)),
        animate=ft.Animation(tokens.ANIM_FAST_MS, ft.AnimationCurve.EASE_OUT),
        on_click=lambda _event, value=mode: on_select(value),
        ink=True,
    )


def build_settings(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    self_test_result = ft.Text("", size=tokens.FONT_XS, color=theme.text_dim(page))

    async def run_self_test(_event=None) -> None:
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

    def confirm_clear_cache(_event=None) -> None:
        def clear(_event2=None) -> None:
            page.pop_dialog()
            controller.clear_cache()

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Clear cached files?"),
                content=ft.Text(
                    "Removes job outputs, picked-file copies, camera/microphone "
                    "captures and temporary files. Save anything you want to keep first."
                ),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda _event2: page.pop_dialog()),
                    ft.FilledButton("Clear cache", on_click=clear),
                ],
            )
        )

    def confirm_clear_console(_event=None) -> None:
        def clear(_event2=None) -> None:
            page.pop_dialog()
            controller.clear_console_history()

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Clear console history?"),
                content=ft.Text(
                    "Removes every saved console cell and its command. Outputs "
                    "already in the queue are not affected."
                ),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda _event2: page.pop_dialog()),
                    ft.FilledButton("Clear history", on_click=clear),
                ],
            )
        )

    appearance = _settings_card(
        page,
        [
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Theme",
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_500,
                            color=theme.text(page),
                        ),
                        ft.Row(
                            controls=[
                                _theme_choice(
                                    page,
                                    mode,
                                    label,
                                    icon,
                                    st.theme_mode,
                                    controller.set_theme_mode,
                                )
                                for mode, label, icon in _THEME_CHOICES
                            ],
                            spacing=tokens.SPACE_SM,
                        ),
                    ],
                    spacing=tokens.SPACE_MD,
                ),
                padding=tokens.SPACE_LG,
            ),
        ],
    )

    engine = _settings_card(
        page,
        [
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(
                                    ft.Icons.MEMORY_ROUNDED,
                                    size=tokens.ICON_MD,
                                    color=theme.primary(page),
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            f"remade-ffmpeg {st.engine_version}",
                                            size=tokens.FONT_MD,
                                            weight=ft.FontWeight.BOLD,
                                            color=theme.text(page),
                                        ),
                                        ft.Text(
                                            f"{st.codec_count} codecs · "
                                            f"{st.format_count} containers · "
                                            f"Python {platform.python_version()} · "
                                            f"{platform.machine()}",
                                            size=tokens.FONT_XS,
                                            color=theme.text_dim(page),
                                        ),
                                    ],
                                    spacing=0,
                                    expand=True,
                                ),
                            ],
                            spacing=tokens.SPACE_SM,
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
                            on_click=lambda _event: page.run_task(run_self_test),
                        ),
                        self_test_result,
                    ],
                    spacing=tokens.SPACE_SM,
                ),
                padding=tokens.SPACE_LG,
            ),
        ],
    )

    update_value = (
        f"v{st.update_data.get('version')} available"
        if st.update_available and st.update_data
        else f"v{APP_VERSION}"
    )
    updates = _settings_card(
        page,
        [
            _setting_row(
                page,
                ft.Icons.SYSTEM_UPDATE_ALT_ROUNDED,
                "Check for updates",
                f"Installed v{APP_VERSION} · build {APP_BUILD_NUMBER}",
                value=update_value,
                on_click=lambda _event: page.run_task(controller.check_updates_now),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.NEW_RELEASES_ROUNDED,
                "What's new",
                "Version and changelog",
                on_click=lambda _event: controller.open_update_dialog(),
            ),
        ],
    )

    notifications = _settings_card(
        page,
        [
            _setting_row(
                page,
                ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED,
                "Notification settings",
                "Job progress, completion and foreground-service alerts",
                on_click=lambda _event: page.run_task(controller.open_notification_settings),
            ),
        ],
    )

    storage = _settings_card(
        page,
        [
            _setting_row(
                page,
                ft.Icons.FOLDER_ROUNDED,
                "Cache",
                str(cache_dir()),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.STORAGE_ROUNDED,
                "App data",
                str(data_dir()),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.CLEANING_SERVICES_ROUNDED,
                "Temporary",
                str(temp_dir()),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.DELETE_SWEEP_ROUNDED,
                "Clear cached files",
                "Outputs, captured media and temporary files",
                on_click=confirm_clear_cache,
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.HISTORY_ROUNDED,
                "Clear console history",
                "Remove every saved console cell and command",
                on_click=confirm_clear_console,
            ),
        ],
    )

    privacy = _settings_card(
        page,
        [
            _setting_row(
                page,
                ft.Icons.SHIELD_OUTLINED,
                "Ad privacy options",
                "Google UMP consent controls personalized ads",
                on_click=lambda _event: page.run_task(controller.ads.show_privacy_options),
            ),
        ],
    )

    about = _settings_card(
        page,
        [
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            APP_NAME,
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.BOLD,
                            color=theme.text(page),
                        ),
                        ft.Text(
                            "Update available · tap to view"
                            if st.update_available
                            else f"Version {APP_VERSION} · build {APP_BUILD_NUMBER}",
                            size=tokens.FONT_XS,
                            color=theme.primary(page)
                            if st.update_available
                            else theme.text_dim(page),
                        ),
                    ],
                    spacing=tokens.SPACE_XXS,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding(
                    tokens.SPACE_LG, tokens.SPACE_MD, tokens.SPACE_LG, tokens.SPACE_SM
                ),
                alignment=ft.Alignment.CENTER,
                ink=True,
                on_click=lambda _event: controller.open_update_dialog(),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.HELP_OUTLINE_ROUNDED,
                "Help & shortcuts",
                "Getting started, commands, keys, limits and diagnostics",
                on_click=lambda _event: controller.open_help(),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.BUG_REPORT_ROUNDED,
                "Report a problem",
                "Copies diagnostics and opens GitHub Issues",
                on_click=lambda _event: page.run_task(controller.report_problem),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.GAVEL_ROUNDED,
                "Open-source licenses",
                "Remade FFmpeg, Flet and every bundled package",
                on_click=lambda _event: show_licenses(page),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.CODE_ROUNDED,
                "Source and releases",
                GITHUB_REPO,
                trailing=_external(page),
                on_click=lambda _event: page.run_task(controller.launch_url, GITHUB_RELEASES),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.EMAIL_OUTLINED,
                "Contact developer",
                CONTACT_EMAIL,
                trailing=_external(page),
                on_click=lambda _event: page.run_task(
                    controller.launch_url,
                    f"mailto:{CONTACT_EMAIL}?subject={APP_NAME}%20{APP_VERSION}",
                ),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.STAR_OUTLINE_ROUNDED,
                "Rate the app",
                "Google Play or GitHub",
                trailing=_external(page),
                on_click=lambda _event: page.run_task(
                    controller.launch_url,
                    PLAY_STORE
                    if getattr(page.platform, "is_mobile", lambda: False)()
                    else GITHUB_REPO,
                ),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.APPS_ROUNDED,
                "More apps from Kiri",
                "kiri.ng/projects",
                trailing=_external(page),
                on_click=lambda _event: page.run_task(controller.launch_url, KIRI_APPS_URL),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.POLICY_OUTLINED,
                "Privacy Policy",
                "How data and ads are handled",
                trailing=_external(page),
                on_click=lambda _event: page.run_task(controller.launch_url, PRIVACY_POLICY_URL),
            ),
            _divider(page),
            _setting_row(
                page,
                ft.Icons.GAVEL_ROUNDED,
                "Terms of Service",
                "The rules for using this app",
                trailing=_external(page),
                on_click=lambda _event: page.run_task(controller.launch_url, TERMS_OF_SERVICE_URL),
            ),
            _divider(page),
            ft.Container(
                content=ft.Text(
                    DISCLAIMER,
                    size=tokens.FONT_XXS,
                    color=theme.text_dim(page),
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=tokens.SPACE_LG,
            ),
        ],
    )

    return ft.Column(
        controls=[
            section(page, "Appearance & Theme"),
            appearance,
            controller.ads.banner("settings-1"),
            section(page, "Engine"),
            engine,
            controller.ads.banner("settings-2"),
            section(page, "Updates"),
            updates,
            section(page, "Notifications"),
            notifications,
            section(page, "Storage & Cache"),
            storage,
            controller.ads.banner("settings-3"),
            section(page, "Privacy"),
            privacy,
            section(page, "About & System Status"),
            about,
            ft.Container(height=tokens.NAV_BAR_CLEARANCE),
        ],
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
