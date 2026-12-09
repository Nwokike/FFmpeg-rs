"""Persisted job history (JSON in the app data directory)."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from core.state import JobRecord
from core.storage_paths import data_dir

logger = logging.getLogger("History")
_MAX = 100
_INTERRUPTED = (
    "Interrupted when the app was closed. Engine 0.9.9 cannot resume a job; run it again."
)


def _path() -> Path:
    return data_dir() / "history.json"


def _active_path() -> Path:
    return data_dir() / "active_jobs.json"


def load() -> list[JobRecord]:
    try:
        rows = json.loads(_path().read_text(encoding="utf-8"))
    except OSError, ValueError:
        return []
    jobs: list[JobRecord] = []
    for row in rows:
        try:
            job = JobRecord(
                id=str(row["id"]),
                op=str(row["op"]),
                input_path=str(row["input_path"]),
                output_path=str(row["output_path"]),
                status=str(row.get("status", "completed")),
                progress=row.get("progress"),
                message=str(row.get("message", "")),
                warnings=list(row.get("warnings") or []),
                error=str(row.get("error", "")),
                created_at=float(row.get("created_at", 0)),
                finished_at=row.get("finished_at"),
                output_size=row.get("output_size"),
                input_size=row.get("input_size"),
                label=str(row.get("label", "")),
            )
        except KeyError, TypeError, ValueError:
            continue
        if job.status in ("pending", "running"):
            job.status = "interrupted"
            job.message = "Interrupted"
            job.error = _INTERRUPTED
            job.finished_at = job.finished_at or time.time()
            job.progress = None
        jobs.append(job)
    return jobs[:_MAX]


def load_active() -> list[JobRecord]:
    """Jobs that were active when the process stopped."""
    try:
        rows = json.loads(_active_path().read_text(encoding="utf-8"))
    except OSError, ValueError:
        return []
    if not isinstance(rows, list):
        return []
    jobs: list[JobRecord] = []
    for row in rows:
        try:
            jobs.append(
                JobRecord(
                    id=str(row["id"]),
                    op=str(row["op"]),
                    input_path=str(row["input_path"]),
                    output_path=str(row["output_path"]),
                    status="interrupted",
                    message="Interrupted",
                    error=_INTERRUPTED,
                    created_at=float(row.get("created_at", 0)),
                    finished_at=time.time(),
                )
            )
        except KeyError, TypeError, ValueError:
            continue
    return jobs


def save_active(jobs: list[JobRecord]) -> None:
    rows = [
        {
            "id": job.id,
            "op": job.op,
            "input_path": job.input_path,
            "output_path": job.output_path,
            "created_at": job.created_at,
        }
        for job in jobs
        if not job.finished
    ]
    try:
        if rows:
            _active_path().write_text(json.dumps(rows, indent=2), encoding="utf-8")
        else:
            clear_active()
    except OSError:
        logger.debug("active job write failed", exc_info=True)


def clear_active() -> None:
    try:
        _active_path().unlink(missing_ok=True)
    except OSError:
        logger.debug("active job clear failed", exc_info=True)


def save(jobs: list[JobRecord]) -> None:
    rows = [
        {
            "id": job.id,
            "op": job.op,
            "input_path": job.input_path,
            "output_path": job.output_path,
            "status": job.status,
            "progress": job.progress,
            "message": job.message,
            "warnings": job.warnings,
            "error": job.error,
            "created_at": job.created_at,
            "finished_at": job.finished_at,
            "output_size": job.output_size,
            "input_size": job.input_size,
            "label": job.label,
        }
        for job in jobs
        if job.finished
    ][:_MAX]
    try:
        _path().write_text(json.dumps(rows, indent=2), encoding="utf-8")
    except OSError:
        logger.debug("history write failed", exc_info=True)
