"""AdMob banner and interstitial service with UMP consent.

The lifecycle follows the user's other shipping apps (Sherlock/Asase):
- one UMP ConsentManager kept alive in ``page.services``;
- a preloaded interstitial plus a fresh self-loading fallback for natural
  breaks;
- a class-level 60 s cooldown shared by every trigger;
- banners created per mount, never cached and re-parented across rebuilds;
- every skip and failure logged, with a diagnostics view in Settings.

Ads are mobile-only. Desktop and web callers get no-ops, so every screen can
build a banner slot unconditionally.
"""

from __future__ import annotations

import logging
import time

import flet as ft

from core.constants import ADMOB_BANNER_UNIT, ADMOB_INTERSTITIAL_UNIT

logger = logging.getLogger("Ads")

try:
    import flet_ads as fta
except ImportError:  # pragma: no cover - desktop/dev without the plugin
    fta = None


class AdService:
    INTERSTITIAL_GAP = 60.0
    _last_interstitial_at: float | None = None

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.consent = None
        self.can_request = False
        self.personalized = True
        self._interstitial = None
        self._ready = False
        self._shown = None
        self._fresh_pending = False
        self._closed = False
        self.last_banner_error = ""
        self.last_interstitial_error = ""
        self.last_consent_error = ""
        self._banner_container: ft.Container | None = None

    # ── platform / consent ─────────────────────────────────────────────────
    def mobile(self) -> bool:
        try:
            if self.page.web:
                return False
            platform = self.page.platform
            return platform in (ft.PagePlatform.ANDROID, ft.PagePlatform.ANDROID_TV)
        except Exception:
            return False

    def _remove_service(self, service) -> None:
        for item in tuple(self.page.services):
            if item is service:
                try:
                    self.page.services.remove(item)
                except ValueError:
                    pass
                return

    async def gather_consent(self) -> None:
        if fta is None or not self.mobile():
            self.can_request = False
            return
        try:
            self.consent = fta.ConsentManager()
            await self.consent.request_consent_info_update()
            await self.consent.load_and_show_consent_form_if_required()
            self.can_request = bool(await self.consent.can_request_ads())
            self.personalized = True
            logger.info("UMP consent completed: can_request=%s", self.can_request)
        except Exception as exc:
            # Income-safe policy fallback: keep ads available, but request
            # non-personalized inventory when the consent state is unknown.
            self.can_request = True
            self.personalized = False
            self.last_consent_error = str(exc)
            logger.warning("UMP consent failed; using non-personalized ads: %s", exc)

    async def show_privacy_options(self) -> str:
        if fta is None or self.consent is None:
            return "no_manager"
        try:
            status = await self.consent.get_privacy_options_requirement_status()
            required = fta.PrivacyOptionsRequirementStatus.REQUIRED
            if status != required and getattr(status, "value", status) != getattr(
                required, "value", required
            ):
                return "not_required"
            await self.consent.show_privacy_options_form()
            self.can_request = bool(await self.consent.can_request_ads())
            return "form_shown"
        except Exception as exc:
            logger.warning("privacy options failed: %s", exc)
            return f"error:{exc}"

    # ── banners ────────────────────────────────────────────────────────────
    def _request(self):
        return fta.AdRequest(
            non_personalized_ads=not self.personalized,
            keywords=["video", "editor", "converter"],
        )

    def mount_banner(self, container: ft.Container) -> None:
        """Put one banner inside a stable shell container.

        The shell builds the container once; consent settling calls this again
        to fill or clear it without re-parenting an existing ad control.
        """
        if (
            self._banner_container is container
            and container.content is not None
            and container.visible
        ):
            return
        old = self._banner_container
        if old is not None and old is not container:
            old.content = None
            old.height = 0
            old.visible = False
        self._banner_container = container
        if fta is None or not self.mobile() or not self.can_request or self._closed:
            container.content = None
            container.height = 0
            container.visible = False
            return
        try:
            ad = fta.BannerAd(
                unit_id=ADMOB_BANNER_UNIT,
                width=320,
                height=50,
                request=self._request(),
                on_load=lambda _e: logger.info("banner loaded"),
                on_error=self._banner_error,
            )
            container.content = ft.Row(
                controls=[ad],
                alignment=ft.MainAxisAlignment.CENTER,
            )
            container.height = 62
            container.visible = True
        except Exception as exc:
            self.last_banner_error = str(exc)
            logger.warning("banner creation failed: %s", exc)
            container.content = None
            container.height = 0
            container.visible = False

    def _banner_error(self, event) -> None:
        self.last_banner_error = str(getattr(event, "data", event))
        logger.warning("banner error: %s", self.last_banner_error)

    def banner(self, slot: str = "main") -> ft.Control:
        """Legacy per-slot banner for screens not yet on the shell slot.

        Creates a fresh control each call; callers should migrate to the shell
        banner so ad views are not rebuilt on every state change.
        """
        if fta is None or not self.mobile() or not self.can_request:
            return ft.Container(height=0, width=0)
        try:
            ad = fta.BannerAd(
                unit_id=ADMOB_BANNER_UNIT,
                width=320,
                height=50,
                request=self._request(),
                on_error=self._banner_error,
            )
            return ft.Container(
                content=ft.Row(
                    controls=[ad],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                height=50,
                alignment=ft.Alignment.CENTER,
            )
        except Exception as exc:
            self.last_banner_error = str(exc)
            logger.debug("banner(%s) failed: %s", slot, exc)
            return ft.Container(height=0, width=0)

    # ── interstitial ───────────────────────────────────────────────────────
    async def preload_interstitial(self) -> None:
        if (
            fta is None
            or not self.mobile()
            or not self.can_request
            or self._closed
            or self._interstitial is not None
        ):
            return
        try:
            ad = fta.InterstitialAd(
                unit_id=ADMOB_INTERSTITIAL_UNIT,
                request=self._request(),
                on_load=self._on_interstitial_loaded,
                on_error=self._on_interstitial_error,
                on_close=self._on_interstitial_closed,
            )
            self._interstitial = ad
            logger.info("interstitial preloading")
        except Exception as exc:
            self.last_interstitial_error = str(exc)
            logger.warning("interstitial preload failed: %s", exc)

    def _on_interstitial_loaded(self, event) -> None:
        self._ready = True
        logger.info("interstitial loaded")

    def _on_interstitial_error(self, event) -> None:
        self.last_interstitial_error = str(getattr(event, "data", event))
        logger.warning("interstitial error: %s", self.last_interstitial_error)
        ad = self._interstitial
        self._interstitial = None
        self._ready = False
        if ad is not None:
            self._remove_service(ad)

    def _on_interstitial_closed(self, event) -> None:
        ad = self._shown
        self._shown = None
        if ad is not None:
            self._remove_service(ad)
        logger.info("interstitial closed")

    async def show_interstitial(self, *, allow_fresh: bool = False) -> bool:
        if fta is None or not self.mobile() or not self.can_request or self._closed:
            return False
        now = time.monotonic()
        last = type(self)._last_interstitial_at
        if last is not None and now - last < self.INTERSTITIAL_GAP:
            logger.debug("interstitial skipped: cooldown")
            return False
        if self._fresh_pending and not allow_fresh:
            return False

        ad = self._interstitial
        if ad is not None and self._ready:
            self._interstitial = None
            self._ready = False
            self._shown = ad
            try:
                await ad.show()
                type(self)._last_interstitial_at = time.monotonic()
                logger.info("interstitial shown")
                return True
            except Exception as exc:
                self.last_interstitial_error = str(exc)
                logger.warning("interstitial show failed: %s", exc)
                self._remove_service(ad)
                self._shown = None
            finally:
                self.page.run_task(self.preload_interstitial)
            return False

        if allow_fresh and not self._fresh_pending:
            await self._show_fresh()
        else:
            self.page.run_task(self.preload_interstitial)
        return False

    async def _show_fresh(self) -> None:
        """Load and show one ad yourself, for natural end-of-flow breaks."""
        try:
            holder: dict = {}
            self._fresh_pending = True

            async def when_loaded(event) -> None:
                ad = holder.get("ad")
                self._fresh_pending = False
                if ad is None:
                    return
                self._shown = ad
                try:
                    await ad.show()
                    type(self)._last_interstitial_at = time.monotonic()
                    logger.info("fresh interstitial shown")
                except Exception as exc:
                    self.last_interstitial_error = str(exc)
                    logger.warning("fresh interstitial show failed: %s", exc)
                    self._remove_service(ad)
                    self._shown = None
                finally:
                    self.page.run_task(self.preload_interstitial)

            def failed(event) -> None:
                self._fresh_pending = False
                self._on_interstitial_error(event)

            ad = fta.InterstitialAd(
                unit_id=ADMOB_INTERSTITIAL_UNIT,
                request=self._request(),
                on_load=lambda event: self.page.run_task(when_loaded, event),
                on_error=failed,
                on_close=self._on_interstitial_closed,
            )
            holder["ad"] = ad
            logger.info("fresh interstitial queued")
        except Exception as exc:
            self._fresh_pending = False
            self.last_interstitial_error = str(exc)
            logger.warning("fresh interstitial failed: %s", exc)

    # ── diagnostics / teardown ─────────────────────────────────────────────
    def diagnostics(self) -> list[tuple[str, str]]:
        rows = [
            ("Platform eligible", "yes" if self.mobile() else "no"),
            ("Consent", "granted" if self.can_request else "not granted"),
            ("Personalized", "yes" if self.personalized else "no"),
            ("Interstitial preloaded", "yes" if self._ready else "no"),
            ("Cooldown", f"{self.INTERSTITIAL_GAP:.0f}s"),
        ]
        if self.last_consent_error:
            rows.append(("Consent error", self.last_consent_error))
        if self.last_banner_error:
            rows.append(("Banner error", self.last_banner_error))
        if self.last_interstitial_error:
            rows.append(("Interstitial error", self.last_interstitial_error))
        return rows

    async def close(self) -> None:
        self._closed = True
        if self._banner_container is not None:
            self._banner_container.content = None
            self._banner_container.height = 0
            self._banner_container.visible = False
            self._banner_container = None
        for ad in (self._interstitial, self._shown):
            if ad is not None:
                self._remove_service(ad)
        self._interstitial = None
        self._shown = None
        self._ready = False
