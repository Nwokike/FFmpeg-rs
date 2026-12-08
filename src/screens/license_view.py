"""Open-source notices, bundled license texts and the source offer."""

from __future__ import annotations

import importlib.metadata as importlib_metadata
import platform
import sys
from pathlib import Path

import flet as ft

from core import theme, tokens
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    CONTACT_EMAIL,
    DISCLAIMER,
    ENGINE_DISTRIBUTION,
    ENGINE_UPSTREAM,
    ENGINE_VERSION,
    GITHUB_RELEASES,
    GITHUB_REPO,
    PATENT_NOTICE,
)

_LICENSES_DIR = Path(__file__).resolve().parent.parent / "LICENSES"
_PY_DISTS = ("flet", "flet-ads", "remade-ffmpeg-pyo3")


def _dist(dist: str) -> tuple[str, str]:
    try:
        meta = importlib_metadata.metadata(dist)
    except Exception:
        return ("", "")
    version = meta.get("Version", "")
    lic = meta.get("License-Expression") or meta.get("License") or ""
    return (version, lic)


def _section(page: ft.Page, title: str) -> ft.Text:
    return ft.Text(
        title.upper(),
        size=tokens.FONT_XS,
        weight=ft.FontWeight.BOLD,
        color=theme.text_dim(page),
    )


def _link(page: ft.Page, value: str) -> ft.Text:
    return ft.Text(
        value,
        size=tokens.FONT_XS,
        color=theme.primary(page),
        selectable=True,
    )


def licenses_view(page: ft.Page) -> ft.Control:
    rows: list[ft.Control] = [
        ft.Text(
            f"{APP_NAME} v{APP_VERSION} · build {APP_BUILD_NUMBER}",
            size=tokens.FONT_LG,
            weight=ft.FontWeight.BOLD,
            color=theme.text(page),
        ),
        ft.Text(
            "This app is an independent, unofficial Flet front-end for the "
            "Remade With Rust FFmpeg engine. The engine is loaded in-process "
            "through the bundled PyO3 extension.",
            size=tokens.FONT_XS,
            color=theme.text_dim(page),
        ),
        ft.Divider(height=1, color=theme.border(page)),
        _section(page, "Engine attribution"),
        ft.Text(
            "Remade FFmpeg (crate `remade-ffmpeg`, library `rff`) is "
            "Copyright (c) 2026 Remade With Rust / Mata Network and "
            "contributors, licensed under Apache-2.0.",
            size=tokens.FONT_SM,
            color=theme.text(page),
        ),
        _link(page, ENGINE_UPSTREAM),
        ft.Divider(height=1, color=theme.border(page)),
        _section(page, "Source availability"),
        ft.Text(
            "The complete source for this application, its PyO3 bindings, the "
            "Mobile Forge recipe and the build scripts is available at the "
            "repository and release links below. It remains available for at "
            "least three years from each release date.",
            size=tokens.FONT_XS,
            color=theme.text_dim(page),
        ),
        _link(page, f"{GITHUB_REPO}/tree/v{APP_VERSION}"),
        _link(page, GITHUB_RELEASES),
        ft.Text(
            f"Source requests: {CONTACT_EMAIL}",
            size=tokens.FONT_XS,
            color=theme.text_dim(page),
            selectable=True,
        ),
        ft.Divider(height=1, color=theme.border(page)),
        _section(page, "Patent notice"),
        ft.Text(
            PATENT_NOTICE,
            size=tokens.FONT_XS,
            color=theme.text_dim(page),
        ),
        ft.Divider(height=1, color=theme.border(page)),
        _section(page, "Native extension"),
        ft.ListTile(
            dense=True,
            content_padding=0,
            title=ft.Text(
                f"{ENGINE_DISTRIBUTION}",
                size=tokens.FONT_SM,
                weight=ft.FontWeight.BOLD,
                color=theme.text(page),
            ),
            subtitle=ft.Text(
                f"Version {_dist(ENGINE_DISTRIBUTION)[0] or ENGINE_VERSION} · "
                f"cp{sys.version_info.major}{sys.version_info.minor} · "
                f"{platform.machine()} · Apache-2.0",
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
        ),
        ft.Divider(height=1, color=theme.border(page)),
        _section(page, "Python dependencies"),
    ]

    for dist in _PY_DISTS:
        version, license_name = _dist(dist)
        rows.append(
            ft.ListTile(
                dense=True,
                content_padding=0,
                title=ft.Text(
                    f"{dist} {version}".strip(),
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                ),
                subtitle=ft.Text(
                    f"License: {license_name or 'See bundled text'}",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(page),
                ),
            )
        )

    rows.append(ft.Divider(height=1, color=theme.border(page)))
    rows.append(_section(page, "Bundled license texts"))
    files = sorted(_LICENSES_DIR.glob("*.txt")) if _LICENSES_DIR.is_dir() else []
    if not files:
        rows.append(
            ft.Text(
                "(license texts are missing from this build)",
                size=tokens.FONT_XS,
                color=theme.warn(page),
            )
        )
    for path in files:
        body = path.read_text(encoding="utf-8", errors="replace")
        rows.append(
            ft.ExpansionTile(
                title=ft.Text(
                    path.stem,
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                    color=theme.text(page),
                ),
                controls=[
                    ft.Container(
                        content=ft.Text(
                            body,
                            size=tokens.FONT_XS,
                            color=theme.text_dim(page),
                            selectable=True,
                        ),
                        padding=tokens.SPACE_SM,
                    )
                ],
            )
        )

    rows.extend(
        [
            ft.Divider(height=1, color=theme.border(page)),
            ft.Text(
                DISCLAIMER,
                size=tokens.FONT_XS,
                color=theme.text_dim(page),
            ),
        ]
    )
    return ft.Column(
        controls=rows,
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def show_licenses(page: ft.Page) -> None:
    width = min(max(300, (page.width or 360) - 48), 760)
    height = min(max(320, (page.height or 640) - 180), 680)
    page.show_dialog(
        ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.DESCRIPTION,
                        size=tokens.ICON_MD,
                        color=theme.primary(page),
                    ),
                    ft.Text(
                        "Open-source licenses",
                        size=tokens.FONT_LG,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                spacing=tokens.SPACE_SM,
            ),
            content=ft.Container(
                content=licenses_view(page),
                width=width,
                height=height,
                padding=ft.Padding.only(right=tokens.SPACE_MD),
            ),
            actions=[
                ft.FilledButton("Close", on_click=lambda _e: page.pop_dialog()),
            ],
        )
    )
