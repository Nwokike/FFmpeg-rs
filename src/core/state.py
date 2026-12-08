"""Application state shared by the controller and screens."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import time


@dataclass
class JobRecord:
    """One queued or finished engine operation."""

    id: str
    op: str
    input_path: str
    output_path: str
    params: dict = field(default_factory=dict)
    status: str = "pending"  # pending, running, completed, failed, cancelled
    progress: float | None = None
    message: str = "Queued"
    warnings: list[str] = field(default_factory=list)
    error: str = ""
    created_at: float = field(default_factory=time)
    finished_at: float | None = None
    output_size: int | None = None

    @property
    def running(self) -> bool:
        return self.status == "running"

    @property
    def finished(self) -> bool:
        return self.status in ("completed", "failed", "cancelled", "interrupted")

    @property
    def cancellable(self) -> bool:
        # Pending jobs of any kind can be removed before the worker starts.
        # Once a transcode is running, engine 0.9.9 has no cancel token.
        return self.status == "pending" or (self.status == "running" and self.op == "remux")


@dataclass
class ConsoleCell:
    """One editable command cell in the console notebook."""

    id: str
    source: str = ""
    job_id: str | None = None
    plan_summary: str = ""
    error: str = ""
    output: list[str] = field(default_factory=list)
    output_cleared: bool = False
    created_at: float = field(default_factory=time)


@dataclass
class AppState:
    active_view: str = "home"
    active_tab: int = 0
    theme_mode: str = "system"
    media_path: str | None = None
    probe: object | None = None
    streams: list = field(default_factory=list)
    stream_metadata: list = field(default_factory=list)
    chapters: list = field(default_factory=list)
    targets: object | None = None
    selected_target: str | None = None
    draft: dict = field(default_factory=dict)
    console_cells: list[ConsoleCell] = field(default_factory=list)
    console_history: list[str] = field(default_factory=list)
    console_active_id: str | None = None
    console_editing: bool = False
    pending_plan: object | None = None
    jobs: list[JobRecord] = field(default_factory=list)
    selected_job_id: str | None = None
    onboarding_done: bool = False
    message: str = ""
    error: str = ""
    engine_error: str = ""
    engine_version: str = "not loaded"
    codec_count: int = 0
    format_count: int = 0
    update_available: bool = False
    update_data: dict | None = None
