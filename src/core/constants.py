"""Application identity and shared constants."""

from __future__ import annotations

import os
import tempfile

APP_NAME = "Remade FFmpeg"
APP_VERSION = "2.0.0"
APP_BUILD_NUMBER = 3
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
    "Media-first studio: one source chooser for files, camera, microphone and URLs, with photos, video posters and audio previews",
    "Convert, Compress, Trim, Filters, Extract, Watermark and Remux built on engine 0.9.9 targets, filters and codecs",
    "Compress to WhatsApp, Discord, email or a custom size with an honest single-pass estimate",
    "Trim with a preview player, drag range and fast copy or a frame-accurate encode",
    "Watermark through the engine overlay graph; extract audio, still frames and GIFs",
    "Jobs sheet, result preview, save/share/open, persistent outputs and searchable History",
    "UMP consent, one visible banner on the main tabs, and 60-second-capped interstitials on meaningful actions",
    "Stable shell: no full-page rebuild, preserved navigation, and real progress/cancel only where the engine provides it",
    "Android arm64-v8a and x86_64 APKs plus AAB; Windows installer and portable zip; Linux deb, rpm and tar.gz with checksums",
    "Engine 0.9.9 still has no concat, transcode progress, subtitle burn, loudness/EQ or image sequences; none of those are faked",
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
