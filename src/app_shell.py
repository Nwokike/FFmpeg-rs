"""Stable application shell: header, navigation, jobs, banner and content host.

The shell is built once. Screen changes replace only the content host; job
progress updates chrome without rebuilding the page. A theme or window-class
change rebuilds the shell (rare) so custom colours and layout stay correct.
"""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.ui import divider, icon_button
from core import theme, tokens
from core.assets import app_icon_svg
from core.constants import APP_NAME, APP_VERSION

_TABS = (
    ("Home", ft.Icons.HOME_OUTLINED, ft.Icons.HOME_ROUNDED),
    ("History", ft.Icons.HISTORY_OUTLINED, ft.Icons.HISTORY_ROUNDED),
    ("Settings", ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS_ROUNDED),
)
_TAB_VIEWS = ("home", "history", "settings")

_TITLES = {
    "home": ("Home", "Your on-device media studio"),
    "history": ("History", "Every export, kept on this device"),
    "settings": ("Settings", "Studio, storage and privacy"),
    "inspector": ("Details", "Everything the engine knows"),
    "convert": ("Convert", "Any output the engine can write"),
    "compress": ("Compress", "Fit a size limit"),
    "trim": ("Trim", "Cut exactly the part you want"),
    "filters": ("Filters", "Shape the picture and sound"),
    "extract": ("Extract", "Audio, stills and GIFs"),
    "remux": ("Remux", "Change container, keep quality"),
    "watermark": ("Watermark", "Overlay an image"),
    "targets": ("Targets", "Every output this file can become"),
    "catalog": ("Catalog", "Codecs and containers"),
    "console": ("Console", "FFmpeg-style command cells"),
    "advanced": ("Advanced", "Power tools and diagnostics"),
    "help": ("Help", "Guides and engine limits"),
}


def _icon(size: int = 32) -> ft.Control:
    return ft.Image(
        src=app_icon_svg(),
        width=size,
        height=size,
        fit=ft.BoxFit.CONTAIN,
    )


class AppShell:
    def __init__(self, controller) -> None:
        self.controller = controller
        self.page = controller.page
        self._layout_class = self._window_class()
        self._banner_state: tuple | None = None
        self._nav_state: tuple | None = None
        self._build_root()

    # ── root construction ──────────────────────────────────────────────────
    def _window_class(self) -> str:
        width = self.page.width or 400
        if width < 600:
            return "compact"
        if width < 900:
            return "medium"
        return "wide"

    def _build_root(self) -> None:
        self._layout_class = self._window_class()
        self.body_host = ft.Container(expand=True)
        self.banner_slot = ft.Container(
            height=0,
            visible=False,
            bgcolor=theme.surface(self.page),
            border=ft.Border.only(top=ft.BorderSide(1, theme.border(self.page))),
            padding=ft.Padding.symmetric(vertical=tokens.SPACE_XS),
            alignment=ft.Alignment.CENTER,
        )
        self.notice = ft.Container(visible=False)
        self.running_banner = ft.Container(visible=False)
        self.header = self._build_header()
        self.nav_host = ft.Container()
        composed = self._compose_root()
        # Flet 1.1.4's web client never paints a SafeArea root.
        self.root = composed if self.page.web else ft.SafeArea(content=composed, expand=True)
        self._sync_nav()
        self._sync_banner(force=True)

    def _compose_root(self) -> ft.Control:
        if self._layout_class == "compact":
            return ft.Column(
                controls=[
                    self.header,
                    self.notice,
                    self.running_banner,
                    self.body_host,
                    self.banner_slot,
                    self.nav_host,
                ],
                spacing=0,
                expand=True,
            )
        return ft.Column(
            controls=[
                self.header,
                self.notice,
                self.running_banner,
                ft.Row(
                    controls=[self.nav_host, self.body_host],
                    spacing=0,
                    expand=True,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                self.banner_slot,
            ],
            spacing=0,
            expand=True,
        )

    def _build_header(self) -> ft.Control:
        page = self.page
        self.back_button = ft.IconButton(
            icon=ft.Icons.ARROW_BACK_ROUNDED,
            icon_size=tokens.ICON_MD,
            icon_color=theme.text(page),
            tooltip="Back",
            visible=False,
            on_click=lambda _e: self.controller.back(),
        )
        self.logo = ft.Container(
            content=_icon(32),
            width=36,
            height=36,
            visible=True,
        )
        self.title_text = ft.Text(
            APP_NAME,
            size=tokens.FONT_LG,
            weight=ft.FontWeight.W_700,
            color=theme.text(page),
            no_wrap=True,
        )
        self.subtitle_text = ft.Text(
            "",
            size=tokens.FONT_XXS,
            color=theme.text_dim(page),
            no_wrap=True,
        )
        self.jobs_badge_text = ft.Text(
            "",
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_700,
            color=theme.on_primary(page),
            no_wrap=True,
        )
        self.jobs_chip = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.BOLT_ROUNDED,
                        size=tokens.ICON_XS,
                        color=theme.primary(page),
                    ),
                    self.jobs_badge_text,
                ],
                spacing=4,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=10, vertical=6),
            border_radius=tokens.RADIUS_PILL,
            bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(page)),
            visible=False,
            ink=True,
            on_click=lambda _e: self.controller.open_jobs(),
        )
        return ft.Container(
            content=ft.Row(
                controls=[
                    self.back_button,
                    self.logo,
                    ft.Column(
                        controls=[self.title_text, self.subtitle_text],
                        spacing=0,
                        expand=True,
                        tight=True,
                    ),
                    self.jobs_chip,
                    icon_button(
                        page,
                        ft.Icons.HELP_OUTLINE_ROUNDED,
                        tooltip="Help",
                        on_click=lambda _e: self.controller.open_help(),
                    ),
                    icon_button(
                        page,
                        ft.Icons.BRIGHTNESS_6_ROUNDED,
                        tooltip="Switch theme",
                        on_click=lambda _e: self.controller.cycle_theme(),
                    ),
                    icon_button(
                        page,
                        ft.Icons.MORE_HORIZ_ROUNDED,
                        tooltip="More",
                        on_click=lambda _e: self.controller.open_menu(),
                    ),
                ],
                spacing=tokens.SPACE_SM,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=tokens.SPACE_LG, vertical=tokens.SPACE_SM),
            bgcolor=theme.bg(page),
        )

    # ── navigation ─────────────────────────────────────────────────────────
    def _nav_index(self) -> int:
        view = self.controller.state.active_view
        return _TAB_VIEWS.index(view) if view in _TAB_VIEWS else 0

    def _sync_nav(self) -> None:
        queue_count = sum(1 for job in self.controller.state.jobs if not job.finished)
        state = (self._layout_class, self._nav_index(), queue_count)
        if state == self._nav_state and self.nav_host.content is not None:
            return
        self._nav_state = state
        if self._layout_class == "compact":
            self.nav_host.content = ft.NavigationBar(
                destinations=[
                    ft.NavigationBarDestination(
                        icon=icon,
                        selected_icon=selected,
                        label=label,
                    )
                    for label, icon, selected in _TABS
                ],
                selected_index=self._nav_index(),
                on_change=lambda e: self.controller.select_tab(int(e.control.selected_index)),
                bgcolor=theme.surface(self.page),
                indicator_color=ft.Colors.with_opacity(
                    tokens.OPACITY_MEDIUM, theme.primary(self.page)
                ),
                label_behavior=ft.NavigationBarLabelBehavior.ALWAYS_SHOW,
            )
            self.nav_host.width = None
            return

        if self._layout_class == "medium":
            self.nav_host.content = ft.Container(
                content=ft.NavigationRail(
                    destinations=[
                        ft.NavigationRailDestination(
                            icon=icon,
                            selected_icon=selected,
                            label=label,
                        )
                        for label, icon, selected in _TABS
                    ],
                    selected_index=self._nav_index(),
                    label_type=ft.NavigationRailLabelType.ALL,
                    min_width=tokens.SIDEBAR_RAIL_WIDTH,
                    group_alignment=-0.9,
                    bgcolor=theme.surface(self.page),
                    indicator_color=ft.Colors.with_opacity(
                        tokens.OPACITY_MEDIUM, theme.primary(self.page)
                    ),
                    on_change=lambda e: self.controller.select_tab(int(e.control.selected_index)),
                ),
                border=ft.Border.only(right=ft.BorderSide(1, theme.border(self.page))),
            )
            self.nav_host.width = tokens.SIDEBAR_RAIL_WIDTH
            return

        active = self._nav_index()
        items: list[ft.Control] = []
        for index, (label, icon, selected) in enumerate(_TABS):
            chosen = index == active
            items.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                selected if chosen else icon,
                                size=tokens.ICON_MD,
                                color=theme.primary(self.page)
                                if chosen
                                else theme.text_dim(self.page),
                            ),
                            ft.Text(
                                label,
                                size=tokens.FONT_SM,
                                weight=ft.FontWeight.W_600 if chosen else ft.FontWeight.W_400,
                                color=theme.text(self.page)
                                if chosen
                                else theme.text_dim(self.page),
                            ),
                        ],
                        spacing=tokens.SPACE_MD,
                    ),
                    padding=ft.Padding.symmetric(
                        horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_MD
                    ),
                    border_radius=tokens.RADIUS_MD,
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary(self.page))
                    if chosen
                    else None,
                    ink=True,
                    on_click=lambda _e, i=index: self.controller.select_tab(i),
                )
            )
        self.nav_host.content = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(height=tokens.SPACE_MD),
                    *items,
                    divider(self.page, vertical_padding=tokens.SPACE_MD),
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(
                                    ft.Icons.TUNE_ROUNDED,
                                    size=tokens.ICON_MD,
                                    color=theme.text_dim(self.page),
                                ),
                                ft.Text(
                                    "Advanced",
                                    size=tokens.FONT_SM,
                                    color=theme.text_dim(self.page),
                                ),
                            ],
                            spacing=tokens.SPACE_MD,
                        ),
                        padding=ft.Padding.symmetric(
                            horizontal=tokens.SPACE_MD, vertical=tokens.SPACE_MD
                        ),
                        border_radius=tokens.RADIUS_MD,
                        ink=True,
                        on_click=lambda _e: self.controller.navigate("advanced"),
                    ),
                    ft.Container(expand=True),
                    ft.Text(
                        f"v{APP_VERSION}",
                        size=tokens.FONT_XXS,
                        color=theme.text_faint(self.page),
                    ),
                    ft.Container(height=tokens.SPACE_SM),
                ],
                spacing=tokens.SPACE_XS,
                expand=True,
            ),
            width=tokens.SIDEBAR_EXPANDED_WIDTH,
            bgcolor=theme.surface(self.page),
            border=ft.Border.only(right=ft.BorderSide(1, theme.border(self.page))),
            padding=ft.Padding.symmetric(horizontal=tokens.SPACE_SM),
        )
        self.nav_host.width = tokens.SIDEBAR_EXPANDED_WIDTH

    # ── refresh ────────────────────────────────────────────────────────────
    def mount(self) -> None:
        self.page.controls.clear()
        self.page.add(self.root)
        self.refresh(force=True)
        self.page.update()

    def rebuild(self) -> None:
        self._nav_state = None
        self._build_root()
        self.page.controls.clear()
        self.page.add(self.root)
        self.refresh(force=True)
        self.page.update()

    def refresh(
        self,
        *,
        content: bool = True,
        chrome: bool = True,
        force: bool = False,
    ) -> None:
        if not self.page.controls:
            return
        if self._window_class() != self._layout_class:
            self.rebuild()
            return
        st = self.controller.state
        if force or content:
            self.body_host.content = self._body()
        if force or chrome:
            self._sync_header()
            self._sync_notice()
            self._sync_running()
            self._sync_banner()
            self._sync_nav()
            self.header.visible = st.onboarding_done
            self.nav_host.visible = st.onboarding_done
        self.page.update()

    def refresh_banner(self) -> None:
        self._sync_banner(force=True)
        self.page.update()

    def _body(self) -> ft.Control:
        st = self.controller.state
        if not st.onboarding_done:
            from screens.onboarding import build_onboarding

            return build_onboarding(self.controller)
        view = st.active_view
        from screens import (
            advanced,
            catalog,
            compress,
            console,
            convert,
            extract,
            filters,
            history,
            home,
            inspector,
            remux,
            settings,
            targets,
            trim,
            watermark,
        )

        builders = {
            "home": home.build_home,
            "history": history.build_history,
            "settings": settings.build_settings,
            "inspector": inspector.build_inspector,
            "convert": convert.build_convert,
            "compress": compress.build_compress,
            "trim": trim.build_trim,
            "filters": filters.build_filters,
            "extract": extract.build_extract,
            "remux": remux.build_remux,
            "watermark": watermark.build_watermark,
            "targets": targets.build_targets,
            "catalog": catalog.build_catalog,
            "console": console.build_console,
            "advanced": advanced.build_advanced,
        }
        builder = builders.get(view, home.build_home)
        return builder(self.controller)

    def _sync_header(self) -> None:
        st = self.controller.state
        tool = st.active_view not in _TAB_VIEWS
        self.back_button.visible = tool and st.onboarding_done
        self.logo.visible = not tool
        title, subtitle = _TITLES.get(st.active_view, (APP_NAME, ""))
        if not st.onboarding_done:
            title, subtitle = APP_NAME, "Set up your studio"
        self.title_text.value = title
        self.subtitle_text.value = subtitle
        active_jobs = [job for job in st.jobs if not job.finished]
        if active_jobs:
            running = next((job for job in active_jobs if job.running), None)
            if running is not None:
                self.jobs_badge_text.value = (
                    f"Working · {len(active_jobs)}" if len(active_jobs) > 1 else "Working"
                )
            else:
                self.jobs_badge_text.value = f"{len(active_jobs)} queued"
            self.jobs_chip.visible = True
        else:
            self.jobs_chip.visible = False

    def _sync_notice(self) -> None:
        st = self.controller.state
        text = st.error or st.message
        if not text:
            self.notice.visible = False
            self.notice.content = None
            return
        is_error = bool(st.error)
        self.notice.content = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.ERROR_OUTLINE if is_error else ft.Icons.INFO_OUTLINE_ROUNDED,
                        size=tokens.ICON_SM,
                        color=theme.danger(self.page) if is_error else theme.primary(self.page),
                    ),
                    ft.Text(
                        text,
                        size=tokens.FONT_XS,
                        color=theme.text(self.page),
                        expand=True,
                        selectable=is_error,
                        max_lines=4,
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE_ROUNDED,
                        icon_size=tokens.ICON_SM,
                        tooltip="Dismiss",
                        on_click=lambda _e: self.controller.clear_notice(),
                    ),
                ],
                spacing=tokens.SPACE_SM,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=tokens.SPACE_LG, vertical=tokens.SPACE_SM),
            bgcolor=ft.Colors.with_opacity(0.08, theme.danger(self.page))
            if is_error
            else ft.Colors.with_opacity(0.06, theme.primary(self.page)),
            border=ft.Border.only(bottom=ft.BorderSide(1, theme.border(self.page))),
        )
        self.notice.visible = True

    def _sync_running(self) -> None:
        running = next((job for job in self.controller.state.jobs if job.running), None)
        if running is None:
            self.running_banner.visible = False
            self.running_banner.content = None
            return
        name = Path(running.output_path).name or running.title
        if running.progress is not None:
            indicator = ft.ProgressBar(
                value=running.progress,
                color=theme.primary(self.page),
                bgcolor=ft.Colors.with_opacity(0.10, theme.primary(self.page)),
                height=4,
            )
        else:
            indicator = ft.ProgressBar(
                color=theme.primary(self.page),
                bgcolor=ft.Colors.with_opacity(0.10, theme.primary(self.page)),
                height=4,
            )
        self.running_banner.content = ft.Container(
            content=ft.Row(
                controls=[
                    ft.ProgressRing(
                        width=18,
                        height=18,
                        stroke_width=2.5,
                        color=theme.primary(self.page),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                f"{running.title} · {name}",
                                size=tokens.FONT_XS,
                                color=theme.text(self.page),
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            indicator,
                        ],
                        spacing=4,
                        expand=True,
                    ),
                    *(
                        [
                            ft.IconButton(
                                icon=ft.Icons.CLOSE_ROUNDED,
                                icon_size=tokens.ICON_SM,
                                tooltip="Cancel",
                                on_click=lambda _e: self.controller.cancel_job(running.id),
                            )
                        ]
                        if running.cancellable
                        else []
                    ),
                ],
                spacing=tokens.SPACE_SM,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=tokens.SPACE_LG, vertical=tokens.SPACE_XS),
            bgcolor=ft.Colors.with_opacity(0.06, theme.primary(self.page)),
            border=ft.Border.only(bottom=ft.BorderSide(1, theme.border(self.page))),
            ink=True,
            on_click=lambda _e: self.controller.open_jobs(),
        )
        self.running_banner.visible = True

    def _sync_banner(self, *, force: bool = False) -> None:
        st = self.controller.state
        ads = self.controller.ads
        eligible = (
            st.onboarding_done and st.active_view in _TAB_VIEWS and ads.mobile() and ads.can_request
        )
        state = (eligible, ads.can_request, st.active_view in _TAB_VIEWS)
        if not force and state == self._banner_state:
            return
        self._banner_state = state
        if not eligible:
            # Keep one banner mounted across main-tab visits; hiding it is not
            # a reason to request a fresh ad every time a tool closes.
            if ads.mobile() and ads.can_request and self.banner_slot.content is not None:
                self.banner_slot.visible = False
                self.banner_slot.height = 0
            else:
                self.banner_slot.content = None
                self.banner_slot.height = 0
                self.banner_slot.visible = False
            return
        if self.banner_slot.content is None:
            ads.mount_banner(self.banner_slot)
        else:
            self.banner_slot.height = 62
            self.banner_slot.visible = True


def build_shell(controller) -> ft.Control:
    """Compatibility helper used by tests and older imports."""
    return controller.shell.root if getattr(controller, "shell", None) else ft.Container()
