"""Share uses the installed flet ShareFile API, not raw path strings."""

from __future__ import annotations

import asyncio

import flet as ft

from services.media_io import MediaIOService


class FakeShare:
    def __init__(self) -> None:
        self.files: list = []

    async def share_files(self, files, **kwargs) -> None:
        self.files = files


def test_share_file_wraps_the_path_in_sharefile(tmp_path) -> None:
    media = tmp_path / "output.mp4"
    media.write_bytes(b"data")

    service = MediaIOService.__new__(MediaIOService)
    service.share = FakeShare()
    asyncio.run(service.share_file(str(media)))

    assert len(service.share.files) == 1
    shared = service.share.files[0]
    assert isinstance(shared, ft.ShareFile)
    assert shared.path == str(media)
    assert shared.name == media.name
