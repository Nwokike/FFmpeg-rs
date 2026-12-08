"""File picking, saving and sharing through Flet services."""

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
        self.extensions = [ext.lstrip(".") for ext in (extensions or []) if ext.strip()]
        self.file_picker = ft.FilePicker()
        self.share = ft.Share()
        for service in (self.file_picker, self.share):
            try:
                page.services.append(service)
            except Exception:
                logger.debug("service mount skipped", exc_info=True)

    def _pick_kwargs(self) -> dict:
        if self.extensions:
            return {
                "file_type": ft.FilePickerFileType.CUSTOM,
                "allowed_extensions": self.extensions,
            }
        return {"file_type": ft.FilePickerFileType.MEDIA}

    async def pick_file(self) -> str | None:
        try:
            result = await self.file_picker.pick_files(
                dialog_title="Select media",
                allow_multiple=False,
                with_data=False,
                **self._pick_kwargs(),
            )
            files = result if isinstance(result, list) else getattr(result, "files", [])
            if not files:
                return None
            selected = files[0]
            if selected.path and Path(selected.path).is_file():
                return selected.path
            if selected.bytes:
                return str(cache_bytes(selected.name, selected.bytes))
            # Content-URI fallback: one retry with bytes attached.
            result = await self.file_picker.pick_files(
                dialog_title="Select media",
                allow_multiple=False,
                with_data=True,
                **self._pick_kwargs(),
            )
            files = result if isinstance(result, list) else getattr(result, "files", [])
            if files and files[0].bytes:
                return str(cache_bytes(files[0].name, files[0].bytes))
        except Exception:
            logger.exception("file pick failed")
        return None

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
                    dialog_title="Save output",
                    file_name=name,
                    src_bytes=data,
                )
            except Exception:
                logger.exception("save dialog failed")
                return None
        # Large files stay out of RAM; copy to Downloads on desktop.
        try:
            downloads = Path.home() / "Downloads"
            if not downloads.is_dir():
                return None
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

    async def share_file(self, path: str) -> None:
        source = Path(path)
        if not source.is_file():
            return
        try:
            await self.share.share_files(
                [ft.ShareFile(path=str(source), name=source.name)],
                title=source.name,
                subject=source.name,
            )
        except Exception:
            logger.exception("share failed")
