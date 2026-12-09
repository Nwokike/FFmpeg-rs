"""File picking, saving, sharing and opening through Flet services."""

from __future__ import annotations

import asyncio
import logging
import shutil
from pathlib import Path

import flet as ft

from core.storage_paths import cache_bytes

logger = logging.getLogger("MediaIO")

MAX_SAF_BYTES = 100 * 1024 * 1024


class MediaIOService:
    def __init__(self, page: ft.Page, extensions: list[str] | None = None) -> None:
        self.page = page
        self.extensions = sorted(
            {ext.lstrip(".").lower() for ext in (extensions or []) if ext.strip()}
        )
        self.file_picker = ft.FilePicker()
        self.share = ft.Share()
        # Linux's Flet client cannot share files; UrlLauncher opens them
        # with the desktop's default application instead.
        self._launcher = ft.UrlLauncher()
        self._pick_lock = asyncio.Lock()
        # Flet 1.1.4 services self-register when constructed under the page
        # context. Keep strong references; do not append them again.
        _ = (self.file_picker, self.share)

    def _file_type(self, kind: str | None) -> ft.FilePickerFileType:
        return {
            "video": ft.FilePickerFileType.VIDEO,
            "audio": ft.FilePickerFileType.AUDIO,
            "image": ft.FilePickerFileType.IMAGE,
        }.get((kind or "").lower(), ft.FilePickerFileType.MEDIA)

    async def _pick(self, *, kind: str | None, multiple: bool, with_data: bool):
        kwargs: dict = {
            "dialog_title": "Select media" if not multiple else "Select media files",
            "allow_multiple": multiple,
            "with_data": with_data,
        }
        if kind not in ("video", "audio", "image") and self.extensions:
            kwargs["file_type"] = ft.FilePickerFileType.CUSTOM
            kwargs["allowed_extensions"] = self.extensions
        else:
            kwargs["file_type"] = self._file_type(kind)
        return await self.file_picker.pick_files(**kwargs)

    @staticmethod
    def _files(result) -> list:
        if isinstance(result, list):
            return result
        return list(getattr(result, "files", None) or [])

    def _adopt(self, selected) -> str | None:
        if selected.path and Path(selected.path).is_file():
            return selected.path
        if selected.bytes:
            return str(cache_bytes(selected.name, selected.bytes))
        return None

    async def pick_file(self, kind: str | None = None) -> str | None:
        """Pick one file, preferring a real path and caching content URIs."""
        async with self._pick_lock:
            try:
                result = await self._pick(kind=kind, multiple=False, with_data=False)
                files = self._files(result)
                if files:
                    path = self._adopt(files[0])
                    if path:
                        return path
                # Mobile content URI: retry with the bytes attached.
                result = await self._pick(kind=kind, multiple=False, with_data=True)
                files = self._files(result)
                if files:
                    return self._adopt(files[0])
            except Exception:
                logger.exception("file pick failed")
            return None

    async def pick_files(self, kind: str | None = None) -> list[str]:
        """Pick several files (batch/queue use)."""
        async with self._pick_lock:
            try:
                result = await self._pick(kind=kind, multiple=True, with_data=False)
                files = self._files(result)
                paths = [self._adopt(item) for item in files]
                missing = [item for item in files if not item.path and not item.bytes]
                if missing:
                    result = await self._pick(kind=kind, multiple=True, with_data=True)
                    retried = self._files(result)
                    if len(retried) == len(files):
                        paths = [self._adopt(item) for item in retried]
                return [path for path in paths if path]
            except Exception:
                logger.exception("multi-file pick failed")
                return []

    async def save_file(self, source_path: str, name: str | None = None) -> str | None:
        src = Path(source_path)
        if not src.is_file():
            return None
        name = name or src.name
        size = src.stat().st_size
        if size <= MAX_SAF_BYTES:
            try:
                data = await asyncio.to_thread(src.read_bytes)
                return await self.file_picker.save_file(
                    dialog_title="Save to device",
                    file_name=name,
                    src_bytes=data,
                )
            except Exception:
                logger.exception("save dialog failed")
                return None
        # Large files stay out of RAM: share sheet is the reliable Android
        # path for SAF-hosted copies.
        try:
            downloads = Path.home() / "Downloads"
            if downloads.is_dir():
                destination = downloads / name
                if destination.exists():
                    for index in range(2, 10_000):
                        candidate = downloads / f"{destination.stem} ({index}){destination.suffix}"
                        if not candidate.exists():
                            destination = candidate
                            break
                await asyncio.to_thread(shutil.copy2, src, destination)
                return str(destination)
        except OSError:
            logger.exception("downloads copy failed")
        return None

    async def share_file(self, path: str, *, title: str | None = None) -> None:
        source = Path(path)
        if not source.is_file():
            return
        page = getattr(self, "page", None)
        is_linux_desktop = getattr(page, "platform", None) == ft.PagePlatform.LINUX and not getattr(
            page, "web", False
        )
        try:
            if is_linux_desktop:
                await self._launcher.launch_url(source.resolve().as_uri())
                return
            await self.share.share_files(
                [ft.ShareFile(path=str(source), name=source.name)],
                title=title or source.name,
                subject=source.name,
            )
        except Exception as exc:
            logger.warning("share unavailable on this platform: %s", exc)

    async def open_file(self, path: str) -> None:
        """Open a finished file in another app (share sheet is the portable path)."""
        await self.share_file(path, title=f"Open {Path(path).name}")
