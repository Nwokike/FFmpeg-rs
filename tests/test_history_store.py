"""Active-job descriptors recover as interrupted, never as running."""

from __future__ import annotations

from core.state import JobRecord
from services import history_store


def _job(**overrides) -> JobRecord:
    values = {
        "id": "job-1",
        "op": "transcode",
        "input_path": "/data/in.mp4",
        "output_path": "/data/out.mp4",
        "status": "running",
    }
    values.update(overrides)
    return JobRecord(**values)


def test_active_job_is_written_and_recovers_as_interrupted(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FLET_APP_STORAGE_DATA", str(tmp_path))
    history_store.save_active([_job()])

    recovered = history_store.load_active()
    assert len(recovered) == 1
    assert recovered[0].status == "interrupted"
    assert recovered[0].finished
    assert "cannot resume" in recovered[0].error


def test_no_active_jobs_removes_the_descriptor(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FLET_APP_STORAGE_DATA", str(tmp_path))
    history_store.save_active([_job()])
    history_store.save_active([_job(status="completed")])
    assert history_store.load_active() == []
    assert not (tmp_path / "active_jobs.json").exists()


def test_persisted_running_row_loads_as_interrupted(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FLET_APP_STORAGE_DATA", str(tmp_path))
    (tmp_path / "history.json").write_text(
        '[{"id":"old","op":"remux","input_path":"/a","output_path":"/b","status":"running"}]',
        encoding="utf-8",
    )
    jobs = history_store.load()
    assert jobs[0].status == "interrupted"
    assert jobs[0].finished
