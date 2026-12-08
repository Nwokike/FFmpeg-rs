"""Application shell: adaptive navigation, brand header and screen body."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from core import theme, tokens
from core.assets import app_icon_svg
from core.constants import APP_NAME, APP_VERSION

_TABS = (
    ("Home", ft.Icons.HOME_OUTLINED, ft.Icons.HOME_ROUNDED),
    ("Console", ft.Icons.TERMINAL_OUTLINED, ft.Icons.TERMINAL_ROUNDED),
    ("Queue", ft.Icons.WORK_HISTORY_OUTLINED, ft.Icons.WORK_HISTORY_ROUNDED),
    ("Settings", ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS_ROUNDED),
)

_TITLES = {
    "home": "Home",
    "console": "Console",
    "queue": "Queue",
    "settings": "Settings",
    "inspector": "Inspector",
    "convert": "Convert",
    "remux": "Remux",
    "trim": "Trim",
    "filters": "Filters",
    "targets": "Targets",
    "catalog": "Catalog",
}


def _icon(page: ft.Page, size: int = 32) -> ft.Control:
    return ft.Image(
        src=app_icon_svg(),
        width=size,
        height=size,
        fit=ft.BoxFit.CONTAIN,
        color=theme.WHITE if not theme.is_light(page) else theme.PRIMARY_DARK,
        color_blend_mode=ft.BlendMode.SRC_IN,
    )


def _theme_button(controller) -> ft.Control:
    icon = {
        "system": ft.Icons.BRIGHTNESS_AUTO_ROUNDED,
        "light": ft.Icons.LIGHT_MODE_ROUNDED,
        "dark": ft.Icons.DARK_MODE_ROUNDED,
    }[controller.state.theme_mode]
    return ft.IconButton(
        icon=icon,
        icon_size=tokens.ICON_MD,
        tooltip=f"Theme: {controller.state.theme_mode}",
        on_click=lambda _e: controller.cycle_theme(),
    )


def _header(controller, title: str | None = None) -> ft.Control:
    page = controller.page
    tool = controller.state.active_view not in ("home", "console", "queue", "settings")
    leading: list[ft.Control] = []
    if tool:
        leading.append(
            ft.IconButton(
                icon=ft.Icons.ARROW_BACK_ROUNDED,
                tooltip="Back",
                on_click=lambda _e: controller.back(),
            )
        )
    else:
        leading.append(_icon(page, 34))
    leading.append(
        ft.Column(
            controls=[
                ft.Text(
                    title or _TITLES.get(controller.state.active_view, APP_NAME),
                    size=tokens.FONT_LG,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                ),
                ft.Text(
                    f"{APP_NAME} · v{APP_VERSION}",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                ),
            ],
            spacing=0,
            expand=True,
        )
    )
    trailing = [_theme_button(controller)]
    return ft.Container(
        content=ft.Row(
            controls=[*leading, *trailing],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=tokens.SPACE_SM,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_SM),
        bgcolor=theme.surface(page),
    )


def _engine_strip(controller) -> ft.Control:
    page = controller.page
    st = controller.state
    if st.engine_error:
        text = "Engine not loaded"
        color = theme.warn(page)
        icon = ft.Icons.ERROR_OUTLINE
    else:
        text = (
            f"remade-ffmpeg {st.engine_version} · {st.codec_count} codecs · "
            f"{st.format_count} containers"
        )
        color = theme.text_dim(page)
        icon = ft.Icons.MEMORY
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(icon, size=tokens.ICON_XS, color=color),
                ft.Text(text, size=tokens.FONT_XS, color=color, expand=True),
            ],
            spacing=tokens.SPACE_XS,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_XS),
        bgcolor=theme.surface_alt(page),
        border=ft.Border.only(bottom=ft.BorderSide(1, theme.border(page))),
    )


def _running_banner(controller) -> ft.Control:
    running = next((job for job in controller.state.jobs if job.running), None)
    if running is None:
        return ft.Container(height=0)
    page = controller.page
    progress = (
        ft.ProgressBar(value=running.progress, color=theme.primary(page), expand=True)
        if running.progress is not None
        else ft.ProgressBar(color=theme.primary(page), expand=True)
    )
    controls: list[ft.Control] = [
        ft.Icon(ft.Icons.SYNC_ROUNDED, size=tokens.ICON_SM, color=theme.primary(page)),
        ft.Column(
            controls=[
                ft.Text(
                    f"{running.op}: {Path(running.output_path).name}",
                    size=tokens.FONT_SM,
                    color=theme.text(page),
                    max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
                progress,
            ],
            spacing=2,
            expand=True,
        ),
    ]
    if running.cancellable:
        controls.append(
            ft.IconButton(
                icon=ft.Icons.CLOSE_ROUNDED,
                icon_size=tokens.ICON_SM,
                tooltip="Cancel",
                on_click=lambda _e: controller.cancel_job(running.id),
            )
        )
    return ft.Container(
        content=ft.Row(
            controls=controls,
            spacing=tokens.SPACE_SM,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_XS),
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_LIGHT, theme.primary(page)),
        border=ft.Border.only(bottom=ft.BorderSide(1, theme.border(page))),
        ink=True,
        on_click=lambda _e: controller.select_tab(2),
    )


def _nav(controller) -> ft.Control:
    page = controller.page
    width = page.width or 400
    active = controller.state.active_tab
    destinations = [
        ft.NavigationBarDestination(icon=icon, selected_icon=selected, label=label)
        for label, icon, selected in _TABS
    ]
    if width < 600:
        return ft.NavigationBar(
            destinations=destinations,
            selected_index=active,
            on_change=lambda e: controller.select_tab(int(e.control.selected_index)),
            bgcolor=theme.surface(page),
            indicator_color=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
            label_behavior=ft.NavigationBarLabelBehavior.ALWAYS_SHOW,
        )
    rail = ft.NavigationRail(
        destinations=[
            ft.NavigationRailDestination(icon=icon, selected_icon=selected, label=label)
            for label, icon, selected in _TABS
        ],
        selected_index=active,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=tokens.SIDEBAR_RAIL_WIDTH,
        group_alignment=-0.9,
        indicator_color=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
        on_change=lambda e: controller.select_tab(int(e.control.selected_index)),
    )
    if width >= 840:
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(height=tokens.SPACE_SM),
                    *[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(
                                        selected if i == active else icon,
                                        size=tokens.ICON_MD,
                                        color=theme.primary(page)
                                        if i == active
                                        else theme.text_dim(page),
                                    ),
                                    ft.Text(label, size=tokens.FONT_SM),
                                ],
                                spacing=tokens.SPACE_MD,
                            ),
                            padding=ft.Padding.symmetric(
                                horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_SM
                            ),
                            border_radius=tokens.RADIUS_MD,
                            bgcolor=ft.Colors.with_opacity(
                                tokens.OPACITY_MEDIUM, theme.primary(page)
                            )
                            if i == active
                            else None,
                            ink=True,
                            on_click=lambda _e, i=i: controller.select_tab(i),
                        )
                        for i, (label, icon, selected) in enumerate(_TABS)
                    ],
                    ft.Container(expand=True),
                ],
                spacing=tokens.SPACE_XS,
                expand=True,
            ),
            width=tokens.SIDEBAR_EXPANDED_WIDTH,
            bgcolor=theme.surface(page),
            border=ft.Border.only(right=ft.BorderSide(1, theme.border(page))),
            padding=ft.Padding.symmetric(horizontal=tokens.SPACE_SM, vertical=tokens.SPACE_SM),
        )
    return rail


def _body(controller) -> ft.Control:
    view = controller.state.active_view
    if not controller.state.onboarding_done:
        from screens.onboarding import build_onboarding

        return build_onboarding(controller)
    if view == "home":
        from screens.home import build_home

        return build_home(controller)
    if view == "inspector":
        from screens.inspector import build_inspector

        return build_inspector(controller)
    if view == "targets":
        from screens.targets import build_targets

        return build_targets(controller)
    if view == "catalog":
        from screens.catalog import build_catalog

        return build_catalog(controller)
    if view == "convert":
        from screens.convert import build_convert

        return build_convert(controller)
    if view == "remux":
        from screens.remux import build_remux

        return build_remux(controller)
    if view == "trim":
        from screens.trim import build_trim

        return build_trim(controller)
    if view == "filters":
        from screens.filters import build_filters

        return build_filters(controller)
    if view == "console":
        from screens.console import build_console

        return build_console(controller)
    if view == "queue":
        from screens.queue import build_queue

        return build_queue(controller)
    from screens.settings import build_settings

    return build_settings(controller)


def build_shell(controller) -> ft.Control:
    page = controller.page
    view = controller.state.active_view
    tab_view = view in ("home", "console", "queue", "settings") and controller.state.onboarding_done

    body = ft.Container(
        content=_body(controller),
        expand=True,
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_MD),
        bgcolor=theme.bg(page),
    )
    if tab_view and (page.width or 400) >= 600:
        body = ft.Row(
            controls=[_nav(controller), body],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
    else:
        body = ft.Column(
            controls=[
                body,
                *([_nav(controller)] if tab_view else []),
            ],
            expand=True,
            spacing=0,
        )

    return ft.SafeArea(
        content=ft.Column(
            controls=[
                _header(controller),
                _engine_strip(controller),
                _running_banner(controller),
                body,
            ],
            spacing=0,
            expand=True,
        ),
        expand=True,
    )
