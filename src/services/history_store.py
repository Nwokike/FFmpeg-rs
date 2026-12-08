"""Persisted job history (JSON in the app data directory)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from core.state import JobRecord
from core.storage_paths import data_dir

logger = logging.getLogger("History")
_MAX = 100


def _path() -> Path:
    return data_dir() / "history.json"


def load() -> list[JobRecord]:
    try:
        rows = json.loads(_path().read_text(encoding="utf-8"))
    except OSError, ValueError:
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
                    status=str(row.get("status", "completed")),
                    progress=row.get("progress"),
                    message=str(row.get("message", "")),
                    warnings=list(row.get("warnings") or []),
                    error=str(row.get("error", "")),
                    created_at=float(row.get("created_at", 0)),
                    finished_at=row.get("finished_at"),
                    output_size=row.get("output_size"),
                )
            )
        except KeyError, TypeError, ValueError:
            continue
    return jobs[:_MAX]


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
        }
        for job in jobs
        if job.finished
    ][:_MAX]
    try:
        _path().write_text(json.dumps(rows, indent=2), encoding="utf-8")
    except OSError:
        logger.debug("history write failed", exc_info=True)
