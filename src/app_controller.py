"""Application controller: owns state, services, jobs and navigation."""

from __future__ import annotations

import asyncio
import logging
import platform
import shutil
import time
import uuid
from pathlib import Path

import flet as ft

from app_shell import build_shell
from core import theme
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    BUNDLE_ID,
    GITHUB_ISSUES,
)
from core.state import AppState, ConsoleCell, JobRecord
from core.storage_paths import cache_dir, temp_dir, unique_output
from services import console_store, history_store, settings_store
from services.ad_service import AdService
from services.command_parser import CommandPlan, parse_command
from services.engine_service import EngineService
from services.job_queue import CancelToken, JobQueue
from services.media_io import MAX_SAF_BYTES, MediaIOService
from services.notification_service import JobNotificationService
from services.update_service import check_for_update

logger = logging.getLogger("Controller")
_UPDATE_CHECK_INTERVAL = 6 * 60 * 60


class AppController:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.state = AppState()
        self.engine = EngineService()
        try:
            media_extensions = self.engine.readable_extensions()
        except Exception:
            media_extensions = None
        self.media = MediaIOService(page, media_extensions)
        self.ads = AdService(page)
        self.jobs = JobQueue(self._run_job, self._jobs_changed)
        self._last_progress_render = 0.0
        self._notified_finished: set[str] = set()
        self._saved_finished: set[str] = set()
        self._active_ids: set[str] = set()
        self._console_plans: dict[str, CommandPlan] = {}
        self._wakelock_on = False
        self._ads_started = False
        self.wakelock = ft.Wakelock()
        if self.wakelock not in page.services:
            page.services.append(self.wakelock)
        self.url_launcher = ft.UrlLauncher()
        if self.url_launcher not in page.services:
            page.services.append(self.url_launcher)
        self.clipboard = ft.Clipboard()
        if self.clipboard not in page.services:
            page.services.append(self.clipboard)
        self.notify = JobNotificationService(
            page, cancel_active=self._cancel_running, open_queue=self._open_queue
        )
        self.notify.mount()

        saved = settings_store.load()
        self.state.theme_mode = saved.get("theme_mode", "system")
        self.state.onboarding_done = bool(saved.get("onboarding_done", False))
        self.page.theme_mode = {
            "system": ft.ThemeMode.SYSTEM,
            "light": ft.ThemeMode.LIGHT,
            "dark": ft.ThemeMode.DARK,
        }.get(self.state.theme_mode, ft.ThemeMode.SYSTEM)

        history = history_store.load()
        if history:
            self.state.jobs = history
        self._recover_interrupted()
        self._notified_finished = {job.id for job in self.state.jobs}
        self._saved_finished = {job.id for job in self.state.jobs if job.finished}
        self.state.console_history = console_store.load()
        self.state.console_cells = [
            ConsoleCell(id=uuid.uuid4().hex, source=source) for source in self.state.console_history
        ]
        if not self.state.console_cells:
            self.state.console_cells.append(ConsoleCell(id=uuid.uuid4().hex))
        self.state.console_active_id = self.state.console_cells[-1].id

        info = self.engine.info()
        self.state.engine_error = info.import_error or ""
        self.state.engine_version = info.version
        self.state.codec_count = info.codecs
        self.state.format_count = info.formats

        try:
            self.jobs.start()
        except RuntimeError:
            page.run_task(self._start_jobs)
        if self.state.onboarding_done:
            page.run_task(self._prepare_ads)
            page.run_task(self.notify.request_permission)
        page.run_task(self._startup_update_check)

    def _recover_interrupted(self) -> None:
        active = history_store.load_active()
        if not active:
            return
        known = {job.id for job in self.state.jobs}
        added = [job for job in active if job.id not in known]
        if added:
            self.state.jobs[0:0] = added
            self.state.message = (
                f"{len(added)} job(s) were interrupted when the app closed; "
                "engine 0.9.9 cannot resume them."
            )
        history_store.save(self.state.jobs)
        history_store.clear_active()

    async def _start_jobs(self) -> None:
        self.jobs.start()

    async def _startup_update_check(self) -> None:
        last = settings_store.load().get("update_checked_at")
        try:
            if last is not None and time.time() - float(last) < _UPDATE_CHECK_INTERVAL:
                return
        except TypeError, ValueError:
            pass
        await self._check_updates(silent=True)

    async def _check_updates(self, silent: bool) -> None:
        try:
            data = await check_for_update()
        except Exception as exc:
            logger.debug("update check failed: %s", exc)
            if not silent:
                self.show_snack(f"Update check failed: {exc}")
            return
        settings_store.set_value("update_checked_at", time.time())
        self.state.update_available = bool(data)
        self.state.update_data = data
        if data and self.page.controls:
            self.render()
        if not silent:
            from components.update_dialog import show_update_dialog

            show_update_dialog(self, data)

    async def check_updates_now(self) -> None:
        self.show_snack("Checking for updates…")
        await self._check_updates(silent=False)

    def open_update_dialog(self) -> None:
        from components.update_dialog import show_update_dialog

        show_update_dialog(self, self.state.update_data if self.state.update_available else None)

    async def _prepare_ads(self) -> None:
        if self._ads_started:
            return
        self._ads_started = True
        await self.ads.gather_consent()
        await self.ads.preload()
        if self.page.controls:
            self.render()

    def _cancel_running(self) -> None:
        for job in self.state.jobs:
            if job.running and job.cancellable:
                self.jobs.cancel(job.id)
                break

    def _open_queue(self) -> None:
        self.select_tab(2)

    async def launch_url(self, url: str) -> None:
        try:
            await self.url_launcher.launch_url(url)
        except Exception:
            self.show_snack(f"Could not open {url}")

    async def _set_wakelock(self, on: bool) -> None:
        if on == self._wakelock_on:
            return
        try:
            if on:
                await self.wakelock.enable()
            else:
                await self.wakelock.disable()
            self._wakelock_on = on
        except Exception:
            logger.debug("wakelock change failed", exc_info=True)

    async def on_lifecycle(self, event) -> None:
        name = getattr(getattr(event, "state", None), "value", "")
        running = [job for job in self.state.jobs if job.running]
        if name in ("resume", "show") and running:
            if not self._wakelock_on:
                await self._set_wakelock(True)
            await self.notify.update(running[0])
        elif name in ("resume", "show") and not running and self._wakelock_on:
            await self._set_wakelock(False)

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
        self.set_theme_mode(order[(order.index(self.state.theme_mode) + 1) % 3])

    def set_theme_mode(self, mode: str) -> None:
        if mode not in ("system", "light", "dark"):
            return
        self.state.theme_mode = mode
        self._save_settings()
        self.page.theme_mode = {
            "system": ft.ThemeMode.SYSTEM,
            "light": ft.ThemeMode.LIGHT,
            "dark": ft.ThemeMode.DARK,
        }[mode]
        self.render()

    def complete_onboarding(self) -> None:
        self.state.onboarding_done = True
        self._save_settings()
        self.page.run_task(self._prepare_ads)
        self.page.run_task(self.notify.request_permission)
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
            info, metadata, chapters = await self.engine.async_probe(self.state.media_path)
            self.state.probe = info
            self.state.stream_metadata = metadata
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
        active = [job for job in self.state.jobs if not job.finished]
        active_ids = {job.id for job in active}
        if active_ids != self._active_ids:
            history_store.save_active(active)
            self._active_ids = active_ids
        running = [job for job in self.state.jobs if job.running]
        if running:
            if not self._wakelock_on:
                self.page.run_task(self._set_wakelock, True)
            self.page.run_task(self.notify.update, running[0], max(0, len(running) - 1))
        else:
            if self._wakelock_on:
                self.page.run_task(self._set_wakelock, False)
            for job in self.state.jobs:
                if job.finished and job.id not in self._notified_finished:
                    self._notified_finished.add(job.id)
                    self.page.run_task(self.notify.finished, job)
        finished = {job.id for job in self.state.jobs if job.finished}
        if finished != self._saved_finished:
            history_store.save(self.state.jobs)
            self._saved_finished = finished
        if not self.page.controls:
            return
        if self.state.console_editing and self.state.active_view == "console":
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

    async def _enqueue_after_ad(self, job: JobRecord) -> None:
        await self.ads.show_interstitial()
        await self.jobs.enqueue(job)

    def _enqueue(self, job: JobRecord, *, navigate: bool = True) -> JobRecord:
        self.state.jobs.insert(0, job)
        active = [item for item in self.state.jobs if not item.finished]
        self._active_ids = {item.id for item in active}
        history_store.save_active(active)
        if navigate:
            self.state.active_view = "queue"
            self.state.active_tab = 2
        self.render()
        self.page.run_task(self._enqueue_after_ad, job)
        return job

    def _make_remux_job(
        self, input_path: str, output_path: str, format_name: str | None = None
    ) -> JobRecord:
        return JobRecord(
            id=uuid.uuid4().hex,
            op="remux",
            input_path=input_path,
            output_path=output_path,
            params={"format": format_name, "overwrite": True},
        )

    def _make_transcode_job(self, spec, input_path: str, output_path: str) -> JobRecord:
        return JobRecord(
            id=uuid.uuid4().hex,
            op="transcode",
            input_path=input_path,
            output_path=output_path,
            params={"spec": spec},
        )

    def start_remux(
        self, input_path: str, output_path: str, format_name: str | None = None
    ) -> JobRecord:
        return self._enqueue(self._make_remux_job(input_path, output_path, format_name))

    def start_transcode(self, spec, input_path: str, output_path: str) -> JobRecord:
        return self._enqueue(self._make_transcode_job(spec, input_path, output_path))

    def get_console_cell(self, cell_id: str | None) -> ConsoleCell | None:
        if cell_id is None:
            return None
        return next(
            (cell for cell in self.state.console_cells if cell.id == cell_id),
            None,
        )

    def active_console_cell(self) -> ConsoleCell | None:
        cell = self.get_console_cell(self.state.console_active_id)
        if cell is not None:
            return cell
        return self.state.console_cells[-1] if self.state.console_cells else None

    def add_console_cell(self, source: str = "") -> ConsoleCell:
        cell = ConsoleCell(id=uuid.uuid4().hex, source=source)
        self.state.console_cells.append(cell)
        self.state.console_active_id = cell.id
        self.render()
        return cell

    def delete_console_cell(self, cell_id: str) -> None:
        cell = self.get_console_cell(cell_id)
        if cell is None:
            return
        self.state.console_cells.remove(cell)
        self._console_plans.pop(cell_id, None)
        if not self.state.console_cells:
            self.state.console_cells.append(ConsoleCell(id=uuid.uuid4().hex))
        if self.state.console_active_id == cell_id:
            self.state.console_active_id = self.state.console_cells[-1].id
        self._save_console_sources()
        self.render()

    def update_console_source(self, cell_id: str, source: str) -> None:
        cell = self.get_console_cell(cell_id)
        if cell is None:
            return
        cell.source = source
        self.state.console_active_id = cell_id

    def set_console_editing(self, cell_id: str | None, editing: bool) -> None:
        if cell_id is not None:
            self.state.console_active_id = cell_id
        self.state.console_editing = editing
        if not editing:
            self._save_console_sources()
            self.page.run_task(self._refresh_console_soon)

    async def _refresh_console_soon(self) -> None:
        await asyncio.sleep(0.15)
        if not self.state.console_editing and self.state.active_view == "console":
            self.render()

    def _save_console_sources(self) -> None:
        sources = [cell.source for cell in self.state.console_cells if cell.source.strip()]
        self.state.console_history = sources[-50:]
        console_store.save(sources)

    def plan_console_cell(self, cell_id: str | None = None, *, run: bool = False) -> None:
        cell = self.get_console_cell(cell_id) or self.active_console_cell()
        if cell is None:
            return
        command = cell.source.strip()
        if not command:
            self.show_snack("Write a command in the cell first")
            return
        self.state.console_active_id = cell.id
        try:
            plan = parse_command(command, engine=self.engine)
        except Exception as exc:
            cell.error = str(exc)
            cell.plan_summary = ""
            self._console_plans.pop(cell.id, None)
            self.render()
            return
        cell.error = ""
        cell.output_cleared = False
        summary = f"plan → {plan.summary()}"
        for note in plan.notes:
            summary += f" · {note}"
        cell.plan_summary = summary
        self._console_plans[cell.id] = plan
        self._remember_command(command)
        self._save_console_sources()
        if run:
            self.start_plan(plan, cell)
        else:
            self.render()

    def start_console_plan(self, cell_id: str) -> None:
        cell = self.get_console_cell(cell_id)
        plan = self._console_plans.get(cell_id)
        if cell is None or plan is None:
            return
        self.start_plan(plan, cell)

    def discard_console_plan(self, cell_id: str) -> None:
        cell = self.get_console_cell(cell_id)
        if cell is None:
            return
        cell.plan_summary = ""
        self._console_plans.pop(cell_id, None)
        self.render()

    def _remember_command(self, command: str) -> None:
        history = self.state.console_history
        if not history or history[-1] != command:
            history.append(command)
        self.state.console_history = history[-50:]

    def clear_console_output(self, cell_id: str) -> None:
        cell = self.get_console_cell(cell_id)
        if cell is None:
            return
        cell.output.clear()
        cell.error = ""
        cell.output_cleared = True
        self.render()

    async def copy_console_command(self, cell_id: str | None = None) -> None:
        cell = self.get_console_cell(cell_id) or self.active_console_cell()
        if cell is not None:
            await self.copy_text(cell.source)

    async def copy_console_output(self, cell_id: str) -> None:
        cell = self.get_console_cell(cell_id)
        if cell is None:
            return
        lines = list(cell.output)
        job = next((item for item in self.state.jobs if item.id == cell.job_id), None)
        if job is not None:
            lines.append(job.message)
            lines.extend(job.warnings)
            if job.error:
                lines.append(job.error)
        await self.copy_text("\n".join(line for line in lines if line))

    def clear_console_history(self) -> None:
        self.state.console_history = []
        console_store.save([])
        self.state.console_cells = [ConsoleCell(id=uuid.uuid4().hex)]
        self.state.console_active_id = self.state.console_cells[0].id
        self._console_plans.clear()
        self.render()

    async def copy_text(self, text: str) -> None:
        if not text.strip():
            self.show_snack("Nothing to copy")
            return
        try:
            await self.clipboard.set(text)
        except Exception:
            self.show_snack("Could not copy to the clipboard")
            return
        self.show_snack("Copied")

    async def open_notification_settings(self) -> None:
        await self.notify.ensure_enabled()

    def open_help(self) -> None:
        from screens.help import show_help

        show_help(self)

    def diagnostics_text(self) -> str:
        lines = [
            f"{APP_NAME} {APP_VERSION} (build {APP_BUILD_NUMBER})",
            f"Bundle: {BUNDLE_ID}",
            f"Engine: remade-ffmpeg {self.state.engine_version}",
            f"Python: {platform.python_version()} ({platform.machine()})",
            f"Platform: {platform.system()} {platform.release()}",
            f"Codecs: {self.state.codec_count} · containers: {self.state.format_count}",
        ]
        problems = [job for job in self.state.jobs if job.error or job.warnings][:5]
        if problems:
            lines.append("Recent job problems:")
            for job in problems:
                detail = job.error or "; ".join(job.warnings)
                lines.append(f"- {job.op} {Path(job.output_path).name}: {detail}")
        return "\n".join(lines)

    async def report_problem(self) -> None:
        await self.copy_text(self.diagnostics_text())
        await self.launch_url(GITHUB_ISSUES)

    def handle_keyboard_event(self, event: ft.KeyboardEvent) -> None:
        from core.shortcuts import Binding

        if Binding("F1").matches(event):
            self.open_help()
            return
        for index in range(4):
            if Binding(str(index + 1), ctrl=True).matches(event):
                self.select_tab(index)
                return
        if self.state.active_view != "console":
            return
        cell = self.active_console_cell()
        if Binding("enter", ctrl=True, shift=True).matches(event):
            if cell is not None:
                self.plan_console_cell(cell.id, run=True)
        elif Binding("enter", ctrl=True).matches(event):
            if cell is not None:
                self.plan_console_cell(cell.id)
        elif Binding("c", ctrl=True, shift=True).matches(event):
            if cell is not None:
                self.page.run_task(self.copy_console_command, cell.id)
        elif Binding("l", ctrl=True).matches(event) and cell is not None:
            self.clear_console_output(cell.id)

    def start_plan(self, plan: CommandPlan, cell: ConsoleCell | None = None) -> None:
        self.state.console_editing = False
        if plan.remux:
            job = self._make_remux_job(plan.inputs[0], plan.output, plan.format_name)
        else:
            try:
                spec = plan.to_spec()
            except Exception as exc:
                self.show_snack(str(exc))
                return
            job = self._make_transcode_job(spec, plan.inputs[0], plan.output)
        if cell is not None:
            cell.job_id = job.id
            cell.plan_summary = ""
            cell.error = ""
            cell.output.clear()
            cell.output_cleared = False
            self._console_plans.pop(cell.id, None)
        self.state.pending_plan = None
        self._enqueue(job, navigate=False)

    def clear_cache(self) -> None:
        if any(not job.finished for job in self.state.jobs):
            self.show_snack("Wait for active jobs before clearing the cache")
            return
        for name in ("outputs", "picked", "captures"):
            shutil.rmtree(cache_dir() / name, ignore_errors=True)
        for child in temp_dir().iterdir():
            if child.is_dir():
                shutil.rmtree(child, ignore_errors=True)
            else:
                try:
                    child.unlink()
                except OSError:
                    pass
        self.show_snack("Cached outputs, captures and temporary files cleared")

    def clear_finished(self) -> None:
        self.state.jobs = [job for job in self.state.jobs if not job.finished]
        history_store.save(self.state.jobs)
        self._saved_finished = set()
        self.render()

    def cancel_job(self, job_id: str) -> None:
        if not self.jobs.cancel(job_id):
            self.show_snack("This job cannot be cancelled by engine 0.9.9")
        self.render()

    async def save_job(self, job: JobRecord) -> None:
        if job.status != "completed":
            return
        path = Path(job.output_path)
        is_mobile = bool(getattr(self.page.platform, "is_mobile", lambda: False)())
        if is_mobile and path.is_file() and path.stat().st_size > MAX_SAF_BYTES:
            await self.media.share_file(job.output_path)
            self.show_snack("Large file opened in the share sheet — choose Save to Files")
            return
        saved = await self.media.save_file(job.output_path)
        if saved:
            self.show_snack(f"Saved to {saved}")

    async def share_job(self, job: JobRecord) -> None:
        if job.status == "completed":
            await self.media.share_file(job.output_path)

    def output_for(self, stem: str, suffix: str) -> Path:
        return unique_output(stem, suffix)
