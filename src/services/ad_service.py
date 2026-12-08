"""AdMob banner/interstitial with UMP consent, using the retired app's IDs.

House rules: one interstitial cooldown for every major action, banners pooled
per slot and consent state, and a failed consent check never silently kills
monetization (it logs and continues, matching the other Kiri apps).
"""

from __future__ import annotations

import logging
import time

import flet as ft

from core import theme, tokens
from core.constants import ADMOB_BANNER_UNIT, ADMOB_INTERSTITIAL_UNIT

logger = logging.getLogger("Ads")

try:
    import flet_ads as fta
except ImportError:
    fta = None


class AdService:
    INTERSTITIAL_GAP = 60.0

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.consent = None
        self.can_request = False
        self._banners: dict[str, ft.Control] = {}
        self._interstitial = None
        self._ready = False
        self._closed = False
        self._last_interstitial_at = 0.0

    def _mobile(self) -> bool:
        try:
            return not self.page.web and self.page.platform in (
                ft.PagePlatform.ANDROID,
                ft.PagePlatform.ANDROID_TV,
            )
        except Exception:
            return False

    async def gather_consent(self) -> None:
        if fta is None:
            self.can_request = False
            return
        if not self._mobile():
            self.can_request = True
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
            # House rule: a consent lookup failure must not silently disable
            # ads. The form still gates personalized requests at the SDK.
            self.can_request = True
            logger.warning("UMP consent failed; continuing with AdMob defaults: %s", exc)

    async def show_privacy_options(self) -> str:
        if fta is None or self.consent is None:
            return "no_manager"
        try:
            status = await self.consent.get_privacy_options_requirement_status()
            if status == fta.PrivacyOptionsRequirementStatus.REQUIRED:
                await self.consent.show_privacy_options_form()
                self.can_request = await self.consent.can_request_ads()
                self._banners.clear()
                return "form_shown"
            return "not_required"
        except Exception as exc:
            logger.warning("privacy options failed: %s", exc)
            return "error"

    def banner(self, slot: str = "home") -> ft.Control:
        if fta is None or not self._mobile() or not self.can_request:
            return ft.Container(height=0)
        key = f"{slot}:{self.can_request}"
        cached = self._banners.get(key)
        if cached is not None:
            return cached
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
            wrapper = ft.Container(
                content=ft.Row(
                    controls=[ad],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                height=50,
                bgcolor=theme.surface(self.page),
                border=ft.Border.only(
                    top=ft.BorderSide(1, theme.border(self.page)),
                    bottom=ft.BorderSide(1, theme.border(self.page)),
                ),
                padding=ft.Padding.symmetric(vertical=tokens.SPACE_XS),
            )
            self._banners[key] = wrapper
            return wrapper
        except Exception as exc:
            logger.warning("banner creation failed for %s: %s", slot, exc)
            return ft.Container(height=0)

    async def preload(self) -> None:
        if fta is None or not self._mobile() or not self.can_request or self._ready or self._closed:
            return
        try:
            ad = fta.InterstitialAd(
                unit_id=ADMOB_INTERSTITIAL_UNIT,
                request=fta.AdRequest(
                    non_personalized_ads=False,
                    keywords=["video", "editor", "converter"],
                ),
                on_load=lambda _e: setattr(self, "_ready", True),
                on_error=self._on_error,
            )
            self._interstitial = ad
            if not any(item is ad for item in self.page.services):
                self.page.services.append(ad)
                self.page.update()
        except Exception as exc:
            logger.debug("interstitial preload failed: %s", exc)

    def _drop_interstitial(self, ad) -> None:
        if ad is not None:
            try:
                self.page.services.remove(ad)
            except ValueError:
                pass
        self._ready = False
        self._interstitial = None

    def _on_error(self, event) -> None:
        logger.debug("interstitial error: %s", getattr(event, "data", event))
        self._drop_interstitial(self._interstitial)

    async def show_interstitial(self) -> bool:
        if fta is None or not self._mobile() or not self.can_request or self._closed:
            return False
        now = time.monotonic()
        if now - self._last_interstitial_at < self.INTERSTITIAL_GAP:
            return False
        ad = self._interstitial
        if ad is None or not self._ready:
            await self.preload()
            return False
        self._last_interstitial_at = now
        self._ready = False
        try:
            await ad.show()
        except Exception as exc:
            logger.warning("interstitial show failed: %s", exc)
            return False
        finally:
            self._drop_interstitial(ad)
            self.page.run_task(self.preload)
        return True

    async def close(self) -> None:
        self._closed = True
        for item in tuple(self.page.services):
            if item is self._interstitial or item is self.consent:
                self.page.services.remove(item)
        self._interstitial = None
        self.consent = None
        self._banners.clear()
