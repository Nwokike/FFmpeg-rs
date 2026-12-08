"""Cross-file identity checks: versions, pins, ABIs and license files."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _pyproject(path: Path) -> dict:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def _cargo_pin(value) -> str:
    return value if isinstance(value, str) else value["version"]


def test_app_version_and_build_are_consistent() -> None:
    root = _pyproject(ROOT / "pyproject.toml")
    native = _pyproject(ROOT / "native" / "pyproject.toml")
    feed = json.loads((ROOT / "version.json").read_text(encoding="utf-8"))

    constants = (ROOT / "src" / "core" / "constants.py").read_text(encoding="utf-8")
    workflow = (ROOT / ".github" / "workflows" / "app.yml").read_text(encoding="utf-8")

    assert root["project"]["version"] == feed["version"] == "2.0.0"
    assert root["tool"]["flet"]["build_number"] == feed["build_number"] == 2
    assert native["project"]["version"] == "0.9.9"
    assert 'APP_VERSION = "2.0.0"' in constants
    assert "APP_BUILD_NUMBER = 2" in constants
    assert 'APP_VERSION: "2.0.0"' in workflow
    assert 'APP_BUILD: "2"' in workflow


def test_engine_pin_is_exact_everywhere() -> None:
    root = _pyproject(ROOT / "pyproject.toml")
    cargo = _pyproject(ROOT / "native" / "Cargo.toml")
    recipe = (ROOT / "recipes" / "remade-ffmpeg-pyo3" / "meta.yaml").read_text(encoding="utf-8")

    assert "remade-ffmpeg-pyo3==0.9.9" in root["project"]["dependencies"]
    assert _cargo_pin(cargo["dependencies"]["remade-ffmpeg"]) == "=0.9.9"
    assert _cargo_pin(cargo["dependencies"]["rff-filter"]) == "=0.9.9"
    assert _cargo_pin(cargo["dependencies"]["rff-resample"]) == "=0.9.9"
    assert _cargo_pin(cargo["dependencies"]["rff-io"]) == "=0.9.9"
    assert 'version: "0.9.9"' in recipe


def test_identity_is_the_retired_ffmpeg_bundle() -> None:
    root = _pyproject(ROOT / "pyproject.toml")
    android = root["tool"]["flet"]["android"]

    assert android["bundle_id"] == "ng.kiri.ffmpeg"
    assert android["meta_data"]["com.google.android.gms.ads.APPLICATION_ID"] == (
        "ca-app-pub-5679949845754640~8554716742"
    )
    assert "flet-ads==1.1.4" in root["project"]["dependencies"]
    assert "ng.kiri.remadeffmpeg" not in (ROOT / "version.json").read_text(encoding="utf-8")


def test_media_extensions_and_desktop_flavor_are_pinned() -> None:
    root = _pyproject(ROOT / "pyproject.toml")
    deps = root["project"]["dependencies"]
    for package in (
        "flet-audio==1.1.4",
        "flet-audio-recorder==1.1.4",
        "flet-camera==1.1.4",
        "flet-permission-handler==1.1.4",
        "flet-video==1.1.4",
    ):
        assert package in deps
    assert root["tool"]["flet"]["desktop_flavor"] == "full"
    permissions = root["tool"]["flet"]["android"]["permission"]
    assert permissions["android.permission.CAMERA"] is True
    assert permissions["android.permission.RECORD_AUDIO"] is True


def test_brand_assets_are_present() -> None:
    for name in ("icon.svg", "icon.png"):
        assert (ROOT / "src" / "assets" / name).is_file()
    for density in ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
        assert (ROOT / "android_res" / f"drawable-{density}" / "ic_stat_ffmpeg.png").is_file()


def test_android_abis_match_the_recipe_exclusion() -> None:
    root = _pyproject(ROOT / "pyproject.toml")
    android = root["tool"]["flet"]["android"]
    recipe = (ROOT / "recipes" / "remade-ffmpeg-pyo3" / "meta.yaml").read_text(encoding="utf-8")

    assert android["target_arch"] == ["arm64-v8a", "x86_64"]
    assert android["split_per_abi"] is True
    assert "excluded_arches: [armeabi-v7a]" in recipe


def test_license_texts_are_shipped_in_both_places() -> None:
    for directory in (ROOT / "LICENSES", ROOT / "src" / "LICENSES"):
        apache = directory / "Apache-2.0.txt"
        notice = directory / "NOTICE-remade-ffmpeg.txt"
        assert apache.is_file()
        assert "Apache License" in apache.read_text(encoding="utf-8")
        assert notice.is_file()
        text = notice.read_text(encoding="utf-8")
        assert "Remade FFmpeg" in text
        assert "Apache License" in text
