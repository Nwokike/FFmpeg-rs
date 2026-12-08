"""Application identity and shared constants."""

from __future__ import annotations

import os
import tempfile

APP_NAME = "Remade FFmpeg"
APP_VERSION = "2.0.0"
APP_BUILD_NUMBER = 2
ORG = "ng.kiri"
COMPANY = "Kiri Research Labs"
BUNDLE_ID = "ng.kiri.ffmpeg"

ENGINE_DISTRIBUTION = "remade-ffmpeg-pyo3"
ENGINE_VERSION = "0.9.9"
ENGINE_UPSTREAM = "https://github.com/Remade-With-Rust/remade_ffmpeg_rs"
REPO_OWNER = "Nwokike"
REPO_NAME = "FFmpeg-rs"
GITHUB_REPO = f"https://github.com/{REPO_OWNER}/{REPO_NAME}"
GITHUB_RELEASES = f"{GITHUB_REPO}/releases/latest"
GITHUB_ISSUES = f"{GITHUB_REPO}/issues"
UPDATE_CONFIG_URL = f"https://raw.githubusercontent.com/{REPO_OWNER}/{REPO_NAME}/main/version.json"
PLAY_STORE = "https://play.google.com/store/apps/details?id=ng.kiri.ffmpeg"
CONTACT_EMAIL = "onyeka@kiri.ng"
KIRI_APPS_URL = "https://kiri.ng/projects"
PRIVACY_POLICY_URL = "https://kiri.ng/privacy"
TERMS_OF_SERVICE_URL = "https://kiri.ng/terms"

# The old FFmpeg AV app is retired; this app takes its identity and AdMob app.
ADMOB_APP_ID = "ca-app-pub-5679949845754640~8554716742"
ADMOB_BANNER_UNIT = "ca-app-pub-5679949845754640/3222499013"
ADMOB_INTERSTITIAL_UNIT = "ca-app-pub-5679949845754640/5194056233"

RELEASE_NOTES = (
    "Full Flet studio for the remade-ffmpeg 0.9.9 engine: Home, Inspector, "
    "Convert, Remux, Trim, Filters, Targets, Catalog, Console, Queue and Settings",
    "Notebook console with editable cells, plan review, real engine output and "
    "Ctrl+Enter shortcuts",
    "Media previews with flet-video and flet-audio; camera and microphone capture "
    "with flet-camera and flet-audio-recorder",
    "House header version/update chip, searchable Help, theme selector and adaptive navigation",
    "Convert, Remux, Trim and Filters follow the engine's Target stream plans and "
    "surface every declared drop",
    "PyO3 engine runs in-process on Android and desktop; no subprocess and no CLI wrapper",
    "Remux has real progress and cancellation; transcode is indeterminate in engine 0.9.9",
    "cp314 wheels and APKs for arm64-v8a and x86_64; armeabi-v7a is excluded "
    "because rusty_h265-accel 0.8.0 needs AtomicU64 on 32-bit ARM",
    "Version 2.0.0 replaces the unpublished 2.0.0 attempt; the last published build was 1.0.0",
    "App identity is ng.kiri.ffmpeg; the retired FFmpeg AV app is replaced",
)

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
    """Return the app cache directory, or the system temp fallback."""
    for key in ("FLET_APP_STORAGE_CACHE", "FLET_APP_STORAGE_DATA"):
        value = os.environ.get(key)
        if value:
            return value
    return tempfile.gettempdir()


def self_test_directory() -> str:
    """Engine self-test scratch space belongs in TEMP, not the user cache."""
    for key in (
        "FLET_APP_STORAGE_TEMP",
        "FLET_APP_STORAGE_CACHE",
        "FLET_APP_STORAGE_DATA",
    ):
        value = os.environ.get(key)
        if value:
            return value
    return tempfile.gettempdir()
