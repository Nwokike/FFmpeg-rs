"""No-op services for the web preview.

Flet 1.1.4's web client refuses to paint once a plugin Service is constructed
(filed upstream); the app is shipped for Android and desktop, so the web build
uses inert replacements to keep the UI inspectable. URL input and the engine
still work in the web preview.
"""

from __future__ import annotations


class NoopMediaIO:
    def __init__(self, page=None, extensions=None) -> None:
        self.page = page
        self.extensions = extensions or []

    async def pick_file(self, kind: str | None = None) -> str | None:
        return None

    async def pick_files(self, kind: str | None = None) -> list[str]:
        return []

    async def save_file(self, source_path: str, name: str | None = None) -> str | None:
        return None

    async def share_file(self, path: str, *, title: str | None = None) -> None:
        return None

    async def open_file(self, path: str) -> None:
        return None


class NoopWakelock:
    async def enable(self) -> None:
        return None

    async def disable(self) -> None:
        return None

    async def is_enabled(self) -> bool:
        return False


class NoopUrlLauncher:
    async def launch_url(self, url: str) -> None:
        return None


class NoopClipboard:
    async def set(self, value: str) -> None:
        return None


class NoopHaptics:
    async def light_impact(self) -> None:
        return None

    async def selection_click(self) -> None:
        return None


class NoopNotifications:
    def mount(self) -> None:
        return None

    async def request_permission(self) -> None:
        return None

    async def update(self, job, queued: int = 0, *, force: bool = False) -> None:
        return None

    async def finished(self, job, queued: int = 0) -> None:
        return None

    async def ensure_enabled(self) -> None:
        return None

    async def open_settings(self) -> None:
        return None

    async def is_enabled(self) -> bool:
        return False

    async def stop(self) -> None:
        return None
