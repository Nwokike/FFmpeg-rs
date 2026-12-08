"""Serial job queue: order, completion, cancellation."""

from __future__ import annotations

import asyncio
import threading

import pytest

from core.state import JobRecord
from services.job_queue import JobQueue


def _job(name: str, op: str = "transcode") -> JobRecord:
    return JobRecord(id=name, op=op, input_path="in", output_path="out")


@pytest.mark.asyncio
async def test_queue_runs_one_job_at_a_time_in_order() -> None:
    seen: list[str] = []

    def runner(job, token, progress):
        seen.append(job.id)
        progress(1.0)
        return {}

    queue = JobQueue(runner, lambda: None)
    queue.start()
    first = _job("a")
    second = _job("b")
    await queue.enqueue(first)
    await queue.enqueue(second)
    for _ in range(50):
        if first.finished and second.finished:
            break
        await asyncio.sleep(0.01)
    assert seen == ["a", "b"]
    assert first.status == second.status == "completed"
    await queue.close()


@pytest.mark.asyncio
async def test_pending_job_can_be_cancelled() -> None:
    started = threading.Event()
    release = threading.Event()

    def runner(job, token, progress):
        started.set()
        release.wait(2)
        return {}

    queue = JobQueue(runner, lambda: None)
    queue.start()
    running = _job("running")
    pending = _job("pending")
    await queue.enqueue(running)
    assert await asyncio.to_thread(started.wait, 2)
    await queue.enqueue(pending)
    assert queue.cancel("pending") is True
    release.set()
    for _ in range(100):
        if running.finished and pending.finished:
            break
        await asyncio.sleep(0.01)
    assert pending.status == "cancelled"
    await queue.close()
