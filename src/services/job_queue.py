"""Serial job queue. One engine operation at a time.

Remux has a real cancel handle. Transcode, as exposed by remade-ffmpeg 0.9.9,
has no progress or cancel; its job is reported as indeterminate and cannot be
cancelled. The queue never fakes either.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass, field

from core.state import JobRecord

logger = logging.getLogger("JobQueue")


@dataclass
class CancelToken:
    event: threading.Event = field(default_factory=threading.Event)
    cancel_cb: Callable[[], None] | None = None

    def cancel(self) -> None:
        self.event.set()
        if self.cancel_cb is not None:
            with contextlib.suppress(Exception):
                self.cancel_cb()


class JobQueue:
    """asyncio queue + one worker thread per running job.

    ``runner`` is synchronous and receives the job, a cancel token and a
    progress callback. It must return a dict with optional ``warnings``.
    """

    def __init__(
        self,
        runner: Callable[[JobRecord, CancelToken, Callable[[float], None]], dict],
        on_change: Callable[[], None],
    ) -> None:
        self._runner = runner
        self._on_change = on_change
        self._queue: asyncio.Queue[JobRecord] = asyncio.Queue()
        self._pending: dict[str, JobRecord] = {}
        self._current: JobRecord | None = None
        self._token: CancelToken | None = None
        self._worker: asyncio.Task | None = None
        self._closed = False

    def start(self) -> None:
        if self._worker is None or self._worker.done():
            self._worker = asyncio.create_task(self._run(), name="engine-job-queue")

    async def enqueue(self, job: JobRecord) -> None:
        self._pending[job.id] = job
        await self._queue.put(job)
        self._on_change()

    def cancel(self, job_id: str) -> bool:
        job = self._pending.get(job_id)
        if job is not None:
            job.status = "cancelled"
            job.message = "Cancelled"
            self._pending.pop(job_id, None)
            self._on_change()
            return True
        if (
            self._current is not None
            and self._current.id == job_id
            and self._token is not None
            and self._current.op == "remux"
        ):
            self._token.cancel()
            return True
        return False

    async def close(self) -> None:
        self._closed = True
        if self._token is not None:
            self._token.cancel()
        if self._worker is not None:
            self._worker.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._worker

    async def _run(self) -> None:
        while not self._closed:
            job = await self._queue.get()
            self._pending.pop(job.id, None)
            if job.status == "cancelled":
                self._on_change()
                continue
            self._current = job
            job.status = "running"
            job.message = "Running"
            job.progress = None if job.op != "remux" else 0.0
            self._on_change()
            token = CancelToken()
            self._token = token
            loop = asyncio.get_running_loop()

            def progress(value: float, *, loop=loop, job=job) -> None:
                loop.call_soon_threadsafe(self._apply_progress, job, value)

            try:
                result = await asyncio.to_thread(self._runner, job, token, progress)
            except Exception as exc:
                job.status = "failed"
                job.error = str(exc)
                job.message = "Failed"
            else:
                job.status = "completed"
                job.message = "Completed"
                job.progress = 1.0
                job.warnings = list(result.get("warnings") or [])
                with contextlib.suppress(OSError):
                    job.output_size = __import__("pathlib").Path(job.output_path).stat().st_size
            finally:
                job.finished_at = __import__("time").time()
                self._current = None
                self._token = None
                self._on_change()

    def _apply_progress(self, job: JobRecord, value: float) -> None:
        if job.status == "running":
            job.progress = max(0.0, min(1.0, value))
            self._on_change()
