"""Ad lifecycle: consent gate, banner mount, preload, cooldown."""

from __future__ import annotations

from types import SimpleNamespace

import flet as ft
import pytest

from services import ad_service


class FakeBanner:
    last = None

    def __init__(self, **kwargs):
        FakeBanner.last = self
        self.kwargs = kwargs
        self.shown = False


class FakeInterstitial:
    last = None

    def __init__(self, **kwargs):
        FakeInterstitial.last = self
        self.kwargs = kwargs
        self.shown = False
        self.on_close = kwargs.get("on_close")

    async def show(self):
        self.shown = True


class FakeConsent:
    can = True
    fail = False

    async def request_consent_info_update(self):
        return None

    async def load_and_show_consent_form_if_required(self):
        return None

    async def can_request_ads(self):
        if FakeConsent.fail:
            raise RuntimeError("UMP unavailable")
        return FakeConsent.can

    async def get_privacy_options_requirement_status(self):
        return "required"

    async def show_privacy_options_form(self):
        return None


class FakePage:
    web = False
    platform = ft.PagePlatform.ANDROID
    width = 420
    height = 900

    def __init__(self):
        self.services = []

    def update(self):
        return None

    def run_task(self, *args, **kwargs):
        return None


@pytest.fixture
def fake_ads(monkeypatch):
    FakeConsent.fail = False
    FakeConsent.can = True
    module = SimpleNamespace(
        BannerAd=FakeBanner,
        InterstitialAd=FakeInterstitial,
        ConsentManager=FakeConsent,
        AdRequest=lambda **kwargs: kwargs,
        PrivacyOptionsRequirementStatus=SimpleNamespace(REQUIRED="required"),
    )
    monkeypatch.setattr(ad_service, "fta", module)
    ad_service.AdService._last_interstitial_at = None
    yield module
    ad_service.AdService._last_interstitial_at = None


@pytest.mark.asyncio
async def test_consent_failure_keeps_non_personalized_ads(fake_ads) -> None:
    FakeConsent.fail = True
    service = ad_service.AdService(FakePage())
    await service.gather_consent()
    assert service.can_request is True
    assert service.personalized is False
    assert "UMP unavailable" in service.last_consent_error


@pytest.mark.asyncio
async def test_banner_requires_consent_and_mounts_once(fake_ads) -> None:
    page = FakePage()
    service = ad_service.AdService(page)
    container = ft.Container()
    service.mount_banner(container)
    assert container.visible is False

    service.can_request = True
    service.mount_banner(container)
    assert container.visible is True
    assert isinstance(container.content, ft.Row)
    assert FakeBanner.last.kwargs["unit_id"]
    first = FakeBanner.last
    service.mount_banner(container)
    assert FakeBanner.last is first


@pytest.mark.asyncio
async def test_preload_and_cooldown(fake_ads) -> None:
    service = ad_service.AdService(FakePage())
    service.can_request = True
    await service.preload_interstitial()
    ad = service._interstitial
    assert ad is not None
    service._ready = True

    assert await service.show_interstitial() is True
    assert ad.shown is True
    assert ad_service.AdService._last_interstitial_at is not None

    assert await service.show_interstitial() is False
