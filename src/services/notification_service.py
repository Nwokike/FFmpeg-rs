"""Persistent job notification + Android foreground service.

While a job runs, a sticky foreground service keeps the process alive when the
app is minimized and shows an ongoing notification. Remux has real progress and
a Cancel action; transcode has neither in engine 0.9.9, so the notification says
so and shows no cancel button.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

import flet as ft

logger = logging.getLogger("Notifications")

FGS_ID = 1
DONE_ID = 2
CHANNEL = "jobs"
CHANNEL_NAME = "Media jobs"
ICON = "ic_stat_ffmpeg"
MIN_INTERVAL = 0.5


def _android(page: ft.Page) -> bool:
    try:
        return not page.web and page.platform in (
            ft.PagePlatform.ANDROID,
            ft.PagePlatform.ANDROID_TV,
        )
    except Exception:
        return False


class JobNotificationService:
    def __init__(self, page: ft.Page, *, cancel_active, open_queue) -> None:
        self.page = page
        self._cancel_active = cancel_active
        self._open_queue = open_queue
        self._ftn = None
        self._svc = None
        self._fg = False
        self._last_at = 0.0

    def mount(self) -> None:
        if not _android(self.page):
            logger.info("notifications are Android-only; service not mounted")
            return
        try:
            import flet_notifications as ftn
        except ImportError:
            logger.info("flet_notifications not installed; notifications off")
            return
        self._ftn = ftn
        try:
            self._svc = ftn.Notifications(android_default_icon=ICON)
            self._svc.on_action = self._on_action
            self._svc.on_tap = lambda _e: self._open_queue()
            # The service self-registers; the controller holds the reference.
        except Exception as exc:
            logger.warning("notification service unavailable: %s", exc)
            self._svc = None

    async def request_permission(self) -> None:
        if self._svc is None:
            return
        try:
            await self._svc.request_permissions()
        except Exception as exc:
            logger.debug("notification permission failed: %s", exc)

    async def is_enabled(self) -> bool:
        if self._svc is None:
            return False
        try:
            return bool(await self._svc.are_notifications_enabled())
        except Exception:
            return False

    async def open_settings(self) -> None:
        if self._svc is None:
            return
        try:
            await self._svc.open_settings()
        except Exception as exc:
            logger.debug("notification settings failed: %s", exc)

    async def ensure_enabled(self) -> None:
        if await self.is_enabled():
            await self.open_settings()
            return
        await self.request_permission()
        if not await self.is_enabled():
            await self.open_settings()

    def _options(self, progress=None):
        ftn = self._ftn
        return ftn.AndroidOptions(
            channel=ftn.NotificationChannel(
                id=CHANNEL, name=CHANNEL_NAME, importance=ftn.AndroidImportance.LOW
            ),
            silent=True,
            only_alert_once=True,
            ongoing=True,
            progress=progress,
        )

    def _actions(self, job):
        ftn = self._ftn
        actions = []
        if job.op == "remux":
            actions.append(
                ftn.NotificationAction(
                    id="cancel", title="Cancel", cancel_notification=True, foreground=True
                )
            )
        actions.append(
            ftn.NotificationAction(
                id="exit", title="Exit", cancel_notification=True, foreground=True
            )
        )
        return actions

    async def update(self, job, queued: int = 0, *, force: bool = False) -> None:
        if self._svc is None or not _android(self.page):
            return
        now = time.monotonic()
        if not force and self._fg and now - self._last_at < MIN_INTERVAL:
            return
        self._last_at = now
        name = Path(job.input_path).name or "media"
        if job.op == "remux" and job.progress is not None:
            pct = max(0, min(100, int(job.progress * 100)))
            body = f"Remux: {name} - {pct}%"
            progress = self._ftn.AndroidProgress(value=pct, max=100)
        else:
            body = f"Transcode: {name} - engine 0.9.9 gives no progress"
            progress = None
        if queued > 0:
            body += f" - {queued} queued"
        try:
            if self._fg:
                await self._svc.show(
                    id=FGS_ID,
                    title="Remade FFmpeg",
                    body=body,
                    actions=self._actions(job),
                    options=self._options(progress),
                )
            else:
                await self.request_permission()
                await self._svc.start_foreground_service(
                    id=FGS_ID,
                    title="Remade FFmpeg",
                    body=body,
                    start_type=self._ftn.AndroidServiceStartType.STICKY,
                    service_types=[self._ftn.AndroidForegroundServiceType.SPECIAL_USE],
                    actions=self._actions(job),
                    options=self._options(progress),
                )
                self._fg = True
        except Exception as exc:
            logger.warning("notification update failed: %s", exc)

    async def finished(self, job, queued: int = 0) -> None:
        if self._svc is None or not _android(self.page):
            return
        if queued > 0:
            return
        try:
            ok = job.status == "completed"
            name = Path(job.output_path).name or "output"
            body = f"Done: {name}" if ok else f"Failed: {job.error or name}"
            if self._fg:
                await self._svc.stop_foreground_service()
                self._fg = False
            await self._svc.show(
                id=DONE_ID,
                title="Remade FFmpeg",
                body=body,
                payload=f"job:{job.id}",
                options=self._ftn.AndroidOptions(channel=CHANNEL, auto_cancel=True),
            )
        except Exception as exc:
            logger.debug("completion notification failed: %s", exc)

    async def stop(self) -> None:
        if self._svc is None:
            return
        try:
            if self._fg:
                await self._svc.stop_foreground_service()
                self._fg = False
            await self._svc.cancel(DONE_ID)
        except Exception as exc:
            logger.debug("notification stop failed: %s", exc)

    def _on_action(self, event) -> None:
        action = getattr(event, "action_id", "")
        if action == "cancel":
            self.page.run_task(self._cancel_and_report)
        elif action == "exit":
            self.page.run_task(self._exit_app)

    async def _cancel_and_report(self) -> None:
        try:
            self._cancel_active()
        except Exception as exc:
            logger.warning("cancel from notification failed: %s", exc)

    async def _exit_app(self) -> None:
        try:
            safe = self._cancel_active()
            if safe is False:
                logger.warning(
                    "Exit from notification refused: a transcode is running and "
                    "engine 0.9.9 cannot cancel it"
                )
                return
            await self.stop()
            self.page.window.close()
        except Exception:
            logger.exception("notification exit failed")
