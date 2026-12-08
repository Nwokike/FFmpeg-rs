"""Application identity and shared constants."""

from __future__ import annotations

import os
import tempfile

APP_NAME = "Remade FFmpeg"
APP_VERSION = "2.1.0"
APP_BUILD_NUMBER = 3
ORG = "ng.kiri"
COMPANY = "Kiri Research Labs"
BUNDLE_ID = "ng.kiri.ffmpeg"

ENGINE_DISTRIBUTION = "remade-ffmpeg-pyo3"
ENGINE_VERSION = "0.9.9"
ENGINE_UPSTREAM = "https://github.com/Remade-With-Rust/remade_ffmpeg_rs"
GITHUB_REPO = "https://github.com/Nwokike/FFmpeg-rs"
GITHUB_RELEASES = f"{GITHUB_REPO}/releases/latest"
PLAY_STORE = "https://play.google.com/store/apps/details?id=ng.kiri.ffmpeg"
CONTACT_EMAIL = "onyeka@kiri.ng"
KIRI_APPS_URL = "https://kiri.ng/projects"
PRIVACY_POLICY_URL = "https://kiri.ng/privacy"
TERMS_OF_SERVICE_URL = "https://kiri.ng/terms"

# The old FFmpeg AV app is retired; this app takes its identity and AdMob app.
ADMOB_APP_ID = "ca-app-pub-5679949845754640~8554716742"
ADMOB_BANNER_UNIT = "ca-app-pub-5679949845754640/3222499013"
ADMOB_INTERSTITIAL_UNIT = "ca-app-pub-5679949845754640/5194056233"

DISCLAIMER = (
    "Remade FFmpeg is an independent, unofficial Flet front-end. It is not "
    "affiliated with, endorsed by, or sponsored by the FFmpeg project, Remade "
    "FFmpeg, Remade With Rust, or Mata Network. FFmpeg is a trademark of "
    "Fabrice Bellard."
)

PATENT_NOTICE = (
    "Apache-2.0 includes a patent license from contributors for their "
    "contributed code. It does not grant third-party codec patents. "
    "H.264/AVC, H.265/HEVC, AAC and other codecs or containers may require "
    "separate patent licenses for encoding, decoding, distribution or use in "
    "some jurisdictions. Remade FFmpeg and this app do not grant those rights."
)


def cache_directory() -> str:
    """Return a writable directory for engine self-test files.

    Flet exposes these synchronously on Android and desktop; fall back to the
    system temp directory only when neither is present.
    """
    for key in ("FLET_APP_STORAGE_CACHE", "FLET_APP_STORAGE_DATA"):
        value = os.environ.get(key)
        if value:
            return value
    return tempfile.gettempdir()
