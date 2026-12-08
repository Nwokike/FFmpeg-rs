"""Release feed checks against the FFmpeg-rs version.json.

The feed is a small JSON file on the repository's main branch. Only HTTPS
links into the project's own hosts are ever opened. Delivery stays in the
browser: the app never downloads or installs an update itself.
"""

from __future__ import annotations

import asyncio
import logging
import re
from urllib.parse import urlsplit

import httpx

from core.constants import (
    APP_BUILD_NUMBER,
    APP_VERSION,
    GITHUB_RELEASES,
    PLAY_STORE,
    UPDATE_CONFIG_URL,
)

logger = logging.getLogger("Updates")

_ALLOWED_HOSTS = ("github.com", "raw.githubusercontent.com", "play.google.com")
_HTTP_TIMEOUT = 10.0
_HTTP_CONNECT_TIMEOUT = 5.0
_HTTP_ATTEMPTS = 2


def is_allowed_launch_url(url: str) -> bool:
    """Only HTTPS links into the project's own domains may launch."""
    if not isinstance(url, str) or not url:
        return False
    try:
        parts = urlsplit(url.replace("\\", "/"))
    except ValueError:
        return False
    if parts.scheme != "https":
        return False
    host = (parts.hostname or "").lower()
    if not host or "@" in host:
        return False
    return any(host == domain or host.endswith(f".{domain}") for domain in _ALLOWED_HOSTS)


def _safe_text(value, limit: int, default: str = "") -> str:
    return value[:limit] if isinstance(value, str) else default


def _safe_url(value, default: str | None = None) -> str | None:
    if not isinstance(value, str) or not value:
        return default
    return value if is_allowed_launch_url(value) else default


def _release_tuple(version) -> tuple[int, ...] | None:
    if not version:
        return None
    value = str(version).strip().lstrip("vV")
    head = re.split(r"[-+a-zA-Z]", value, maxsplit=1)[0]
    parts = head.split(".")
    if not parts or not any(part.isdigit() for part in parts):
        return None
    numbers = [int(part) for part in parts if part.isdigit()]
    while len(numbers) < 3:
        numbers.append(0)
    return tuple(numbers)


def is_newer(remote_build, remote_version=None) -> bool:
    """True when the feed is ahead by build number or by version string."""
    try:
        if int(remote_build) > APP_BUILD_NUMBER:
            return True
    except TypeError, ValueError:
        logger.debug("Unparseable remote build %r; comparing versions", remote_build)
    remote = _release_tuple(remote_version)
    local = _release_tuple(APP_VERSION)
    return bool(remote and local and remote > local)


async def _fetch(client: httpx.AsyncClient, url: str) -> httpx.Response:
    last_error: Exception | None = None
    for attempt in range(_HTTP_ATTEMPTS):
        try:
            response = await client.get(url)
            if response.status_code >= 500 and attempt + 1 < _HTTP_ATTEMPTS:
                await asyncio.sleep(1.0)
                continue
            return response
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            last_error = exc
            if attempt + 1 < _HTTP_ATTEMPTS:
                await asyncio.sleep(1.0)
                continue
    raise RuntimeError(f"Network error: {last_error}")


async def check_for_update(config_url: str = UPDATE_CONFIG_URL) -> dict | None:
    """Return the update payload when the feed is ahead, otherwise None.

    Network failures raise RuntimeError so the caller can distinguish a failed
    check from a confirmed up-to-date build.
    """
    timeout = httpx.Timeout(_HTTP_TIMEOUT, connect=_HTTP_CONNECT_TIMEOUT)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        response = await _fetch(client, config_url)

    if response.status_code == 404:
        return None
    if response.status_code != 200:
        logger.debug("Update feed returned HTTP %s", response.status_code)
        return None

    try:
        data = response.json()
    except ValueError:
        logger.warning("Update feed is not valid JSON")
        return None
    if not isinstance(data, dict):
        return None

    build = data.get("build_number") or 0
    if not is_newer(build, data.get("version")):
        return None

    kind = data.get("type")
    return {
        "version": _safe_text(data.get("version"), 50, APP_VERSION),
        "build_number": build,
        "type": kind if kind in ("update", "announcement") else "update",
        "title": _safe_text(data.get("title"), 500),
        "release_notes": _safe_text(data.get("release_notes"), 10000),
        "mandatory": data.get("mandatory") is True,
        "github_url": _safe_url(data.get("github_url"), GITHUB_RELEASES),
        "playstore_url": _safe_url(data.get("playstore_url"), PLAY_STORE),
    }
