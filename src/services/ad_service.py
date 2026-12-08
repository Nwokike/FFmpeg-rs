"""AdMob banner/interstitial with UMP consent, using the retired app's IDs."""

from __future__ import annotations

import logging
import time

import flet as ft

from core.constants import ADMOB_BANNER_UNIT, ADMOB_INTERSTITIAL_UNIT

logger = logging.getLogger("Ads")

try:
    import flet_ads as fta
except ImportError:
    fta = None


class AdService:
    COOLDOWN_S = 90.0

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.consent = None
        self.can_request = False
        self._banner: ft.Control | None = None
        self._interstitial = None
        self._ready = False
        self._last_shown = 0.0

    def _mobile(self) -> bool:
        try:
            return bool(self.page.platform and self.page.platform.is_mobile())
        except Exception:
            return False

    async def gather_consent(self) -> None:
        if fta is None or not self._mobile():
            self.can_request = False
            return
        try:
            self.consent = fta.ConsentManager()
            if not any(item is self.consent for item in self.page.services):
                self.page.services.append(self.consent)
                self.page.update()
            await self.consent.request_consent_info_update()
            await self.consent.load_and_show_consent_form_if_required()
            self.can_request = await self.consent.can_request_ads()
        except Exception as exc:
            self.can_request = False
            logger.warning("UMP consent failed; ads stay off: %s", exc)

    async def show_privacy_options(self) -> None:
        if fta is None or self.consent is None:
            return
        try:
            status = await self.consent.get_privacy_options_requirement_status()
            if status == fta.PrivacyOptionsRequirementStatus.REQUIRED:
                await self.consent.show_privacy_options_form()
                self.can_request = await self.consent.can_request_ads()
        except Exception as exc:
            logger.debug("privacy options unavailable: %s", exc)

    def banner(self, slot: str = "home") -> ft.Control:
        if fta is None or not self._mobile() or not self.can_request:
            return ft.Container(height=0)
        if self._banner is not None:
            return self._banner
        try:
            ad = fta.BannerAd(
                unit_id=ADMOB_BANNER_UNIT,
                width=320,
                height=50,
                request=fta.AdRequest(
                    non_personalized_ads=False,
                    keywords=["video", "editor", "converter"],
                ),
                on_error=lambda e: logger.debug("banner error: %s", getattr(e, "data", e)),
            )
            self._banner = ft.Container(content=ad, alignment=ft.Alignment.CENTER, height=50)
            return self._banner
        except Exception as exc:
            logger.warning("banner creation failed: %s", exc)
            return ft.Container(height=0)

    async def preload(self) -> None:
        if fta is None or not self._mobile() or not self.can_request or self._ready:
            return
        try:
            ad = fta.InterstitialAd(
                unit_id=ADMOB_INTERSTITIAL_UNIT,
                request=fta.AdRequest(
                    non_personalized_ads=False,
                    keywords=["video", "editor", "converter"],
                ),
                on_load=lambda _e: setattr(self, "_ready", True),
                on_error=lambda e: logger.debug("interstitial error: %s", getattr(e, "data", e)),
            )
            self._interstitial = ad
            if not any(item is ad for item in self.page.services):
                self.page.services.append(ad)
                self.page.update()
        except Exception as exc:
            logger.debug("interstitial preload failed: %s", exc)

    async def show_interstitial(self) -> bool:
        if (
            fta is None
            or not self._mobile()
            or not self.can_request
            or not self._ready
            or time.time() - self._last_shown < self.COOLDOWN_S
        ):
            return False
        ad = self._interstitial
        if ad is None:
            return False
        self._last_shown = time.time()
        self._ready = False
        self._interstitial = None
        try:
            await ad.show()
            return True
        except Exception as exc:
            logger.debug("interstitial show failed: %s", exc)
            return False
