"""Application controller: owns state, services, jobs and navigation."""

from __future__ import annotations

import logging
import time
import uuid
from pathlib import Path

import flet as ft

from app_shell import build_shell
from core import theme
from core.state import AppState, JobRecord
from core.storage_paths import unique_output
from services import settings_store
from services.ad_service import AdService
from services.command_parser import CommandPlan
from services.engine_service import EngineService
from services.job_queue import CancelToken, JobQueue
from services.media_io import MediaIOService

logger = logging.getLogger("Controller")


class AppController:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.state = AppState()
        self.engine = EngineService()
        self.media = MediaIOService(page)
        self.ads = AdService(page)
        self.jobs = JobQueue(self._run_job, self._jobs_changed)
        self._last_progress_render = 0.0
        self._ad_jobs: set[str] = set()

        saved = settings_store.load()
        self.state.theme_mode = saved.get("theme_mode", "system")
        self.state.onboarding_done = bool(saved.get("onboarding_done", False))
        self.page.theme_mode = {
            "system": ft.ThemeMode.SYSTEM,
            "light": ft.ThemeMode.LIGHT,
            "dark": ft.ThemeMode.DARK,
        }.get(self.state.theme_mode, ft.ThemeMode.SYSTEM)

        info = self.engine.info()
        self.state.engine_error = info.import_error or ""
        self.state.engine_version = info.version
        self.state.codec_count = info.codecs
        self.state.format_count = info.formats

        try:
            self.jobs.start()
        except RuntimeError:
            page.run_task(self._start_jobs)
        page.run_task(self._prepare_ads)

    async def _start_jobs(self) -> None:
        self.jobs.start()

    async def _prepare_ads(self) -> None:
        await self.ads.gather_consent()
        await self.ads.preload()

    # ── rendering ─────────────────────────────────────────────────────────
    def render(self) -> None:
        self.page.bgcolor = theme.bg(self.page)
        self.page.controls.clear()
        self.page.add(build_shell(self))
        self.page.update()

    def show_snack(self, message: str) -> None:
        if not message:
            return
        snack = ft.SnackBar(
            content=ft.Text(message, color=theme.text(self.page), size=12),
            bgcolor=theme.surface_alt(self.page),
            behavior=ft.SnackBarBehavior.FLOATING,
            show_close_icon=True,
            duration=3000,
            open=True,
        )
        self.page.overlay.append(snack)
        self.page.update()

    # ── navigation / theme ────────────────────────────────────────────────
    def navigate(self, view: str) -> None:
        self.state.active_view = view
        self.render()

    def select_tab(self, index: int) -> None:
        self.state.active_tab = index
        self.state.active_view = ("home", "console", "queue", "settings")[index]
        self.render()

    def back(self) -> None:
        self.state.active_view = "home"
        self.state.active_tab = 0
        self.render()

    def cycle_theme(self) -> None:
        order = ("system", "light", "dark")
        self.state.theme_mode = order[(order.index(self.state.theme_mode) + 1) % 3]
        self._save_settings()
        self.page.theme_mode = {
            "system": ft.ThemeMode.SYSTEM,
            "light": ft.ThemeMode.LIGHT,
            "dark": ft.ThemeMode.DARK,
        }[self.state.theme_mode]
        self.render()

    def complete_onboarding(self) -> None:
        self.state.onboarding_done = True
        self._save_settings()
        self.render()

    def _save_settings(self) -> None:
        settings_store.save(
            {
                "theme_mode": self.state.theme_mode,
                "onboarding_done": self.state.onboarding_done,
            }
        )

    # ── media ─────────────────────────────────────────────────────────────
    async def pick_media(self, then: str | None = None) -> None:
        path = await self.media.pick_file()
        if not path:
            return
        self.state.media_path = path
        self.state.message = "Probing…"
        self.state.error = ""
        self.render()
        await self.load_probe()
        if then:
            self.state.active_view = then
        self.render()

    async def load_probe(self) -> None:
        if not self.state.media_path:
            return
        try:
            info, _metadata, chapters = await self.engine.async_probe(self.state.media_path)
            self.state.probe = info
            self.state.chapters = chapters
            try:
                self.state.streams = await self.engine.async_streams(self.state.media_path)
            except Exception:
                self.state.streams = []
            self.state.targets = await self.engine.async_targets(self.state.media_path)
            self.state.message = ""
        except Exception as exc:
            self.state.error = str(exc)
            self.state.probe = None
            self.state.targets = None
            self.state.message = ""
            logger.exception("probe failed")

    def set_media(self, path: str) -> None:
        self.state.media_path = path
        self.state.active_view = "inspector"
        self.page.run_task(self.load_probe)
        self.render()

    # ── jobs ──────────────────────────────────────────────────────────────
    def _jobs_changed(self) -> None:
        for job in self.state.jobs:
            if job.status == "completed" and job.id not in self._ad_jobs:
                self._ad_jobs.add(job.id)
                self.page.run_task(self.ads.show_interstitial)
        if not self.page.controls:
            return
        now = time.monotonic()
        running = any(job.running for job in self.state.jobs)
        if running and now - self._last_progress_render < 0.25:
            return
        self._last_progress_render = now
        self.render()

    def _run_job(self, job: JobRecord, token: CancelToken, progress) -> dict:
        if job.op == "remux":
            remux = self.engine.remux_job(
                job.input_path,
                job.output_path,
                job.params.get("format"),
                bool(job.params.get("overwrite", True)),
            )
            token.cancel_cb = remux.cancel
            report = remux.run(progress)
        else:
            report = self.engine.transcode(job.params["spec"])
        return {"warnings": list(report.warnings)}

    def _enqueue(self, job: JobRecord) -> None:
        self.state.jobs.insert(0, job)
        self.page.run_task(self.jobs.enqueue, job)
        self.state.active_view = "queue"
        self.state.active_tab = 2
        self.render()

    def start_remux(
        self, input_path: str, output_path: str, format_name: str | None = None
    ) -> None:
        self._enqueue(
            JobRecord(
                id=uuid.uuid4().hex,
                op="remux",
                input_path=input_path,
                output_path=output_path,
                params={"format": format_name, "overwrite": True},
            )
        )

    def start_transcode(self, spec, input_path: str, output_path: str) -> None:
        self._enqueue(
            JobRecord(
                id=uuid.uuid4().hex,
                op="transcode",
                input_path=input_path,
                output_path=output_path,
                params={"spec": spec},
            )
        )

    def start_plan(self, plan: CommandPlan) -> None:
        if plan.remux:
            self.start_remux(plan.inputs[0], plan.output, plan.format_name)
        else:
            try:
                spec = plan.to_spec()
            except Exception as exc:
                self.show_snack(str(exc))
                return
            self.start_transcode(spec, plan.inputs[0], plan.output)
        cell = self.state.console_cells[-1] if self.state.console_cells else None
        if cell is not None and self.state.jobs:
            cell["job_id"] = self.state.jobs[0].id
        self.state.pending_plan = None

    def cancel_job(self, job_id: str) -> None:
        if not self.jobs.cancel(job_id):
            self.show_snack("This job cannot be cancelled by engine 0.9.9")
        self.render()

    async def save_job(self, job: JobRecord) -> None:
        if job.status != "completed":
            return
        saved = await self.media.save_file(job.output_path)
        if saved:
            self.show_snack(f"Saved to {saved}")

    async def share_job(self, job: JobRecord) -> None:
        if job.status == "completed":
            await self.media.share_file(job.output_path)

    def output_for(self, stem: str, suffix: str) -> Path:
        return unique_output(stem, suffix)
