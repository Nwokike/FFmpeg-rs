#!/usr/bin/env python3
"""Package a Flet Linux bundle as .deb, .rpm and a portable .tar.gz.

Usage (CI):
    python scripts/package_linux.py --version 2.0.0 --build 3 \
        --bundle build/linux --out dist

The bundle is produced by ``flet build linux``. ``fpm`` must be installed for
the .deb/.rpm outputs; the portable tarball is always produced.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

APP = "remade-ffmpeg"
PRODUCT = "Remade FFmpeg"
VENDOR = "Kiri Research Labs"
MAINTAINER = "Kiri Research Labs <onyeka@kiri.ng>"
URL = "https://github.com/Nwokike/FFmpeg-rs"
LICENSE = "Apache-2.0"
DESCRIPTION = (
    "On-device media studio powered by the Remade FFmpeg Rust engine: "
    "convert, compress, trim, filter, extract and remux."
)

DEB_DEPENDS = [
    "libgtk-3-0 | libgtk-3-0t64",
    "libmpv2",
    "libgstreamer1.0-0",
    "gstreamer1.0-plugins-base",
    "gstreamer1.0-plugins-good",
    "gstreamer1.0-plugins-bad",
    "gstreamer1.0-plugins-ugly",
    "gstreamer1.0-libav",
    "libasound2 | libasound2t64",
]
RPM_DEPENDS = [
    "gtk3",
    "mpv-libs",
    "gstreamer1",
    "gstreamer1-plugins-base",
    "gstreamer1-plugins-good",
    "gstreamer1-plugins-bad-free",
    "gstreamer1-plugins-ugly-free",
    "gstreamer1-libav",
    "alsa-lib",
]


def _run(cmd: list[str], *, cwd: Path | None = None) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def _find_binary(bundle: Path) -> Path:
    candidates = [
        bundle / APP,
        bundle / PRODUCT,
        bundle / "ffmpeg",
        *sorted(p for p in bundle.iterdir() if p.is_file() and os.access(p, os.X_OK)),
    ]
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    for candidate in bundle.rglob("*"):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    raise SystemExit(f"no executable found in {bundle}")


def stage(bundle: Path, stage: Path, version: str) -> Path:
    if stage.exists():
        shutil.rmtree(stage)
    lib_dir = stage / "usr" / "lib" / APP
    bin_dir = stage / "usr" / "bin"
    applications = stage / "usr" / "share" / "applications"
    icons = stage / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps"
    pixmaps = stage / "usr" / "share" / "pixmaps"
    metainfo = stage / "usr" / "share" / "metainfo"
    for directory in (lib_dir, bin_dir, applications, icons, pixmaps, metainfo):
        directory.mkdir(parents=True, exist_ok=True)

    shutil.copytree(bundle, lib_dir, dirs_exist_ok=True)
    binary = _find_binary(lib_dir)
    binary.chmod(0o755)
    link = bin_dir / APP
    if link.exists() or link.is_symlink():
        link.unlink()
    relative = binary.relative_to(lib_dir)
    link.symlink_to(f"/usr/lib/{APP}/{relative}")

    root = Path(__file__).resolve().parents[1]
    icon = root / "src" / "assets" / "icon.png"
    if icon.is_file():
        shutil.copy2(icon, icons / f"{APP}.png")
        shutil.copy2(icon, pixmaps / f"{APP}.png")
    desktop = root / "packaging" / "linux" / f"{APP}.desktop"
    if desktop.is_file():
        shutil.copy2(desktop, applications / f"{APP}.desktop")
    meta = root / "packaging" / "linux" / f"{APP}.metainfo.xml"
    if meta.is_file():
        shutil.copy2(meta, metainfo / "ng.kiri.ffmpeg.metainfo.xml")
    return binary


def package(args: argparse.Namespace) -> None:
    bundle = Path(args.bundle).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    import tempfile

    stage_dir = Path(tempfile.mkdtemp(prefix=f"{APP}-stage-"))
    stage(bundle, stage_dir, args.version)

    tar = out / f"{APP}-{args.version}-linux-x64.tar.gz"
    _run(["tar", "-czf", str(tar), "-C", str(bundle), "."])

    if args.no_package:
        print(f"staged {stage_dir}; tarball {tar}")
        return

    if shutil.which("fpm") is None:
        raise SystemExit("fpm is required for .deb/.rpm (gem install fpm)")

    deb = out / f"RemadeFFmpeg_{args.version}_{args.build}_amd64.deb"
    rpm = out / f"RemadeFFmpeg-{args.version}-{args.build}.x86_64.rpm"
    common = [
        "fpm",
        "-s",
        "dir",
        "-n",
        APP,
        "-v",
        args.version,
        "--iteration",
        str(args.build),
        "--description",
        DESCRIPTION,
        "--maintainer",
        MAINTAINER,
        "--url",
        URL,
        "--license",
        LICENSE,
        "--vendor",
        VENDOR,
        "--category",
        "video",
        "-C",
        str(stage_dir),
    ]
    _run(
        [
            *common,
            "-t",
            "deb",
            "--architecture",
            "amd64",
            *[f"--depends={dep}" for dep in DEB_DEPENDS],
            "-p",
            str(deb),
            ".",
        ]
    )
    _run(
        [
            *common,
            "-t",
            "rpm",
            "--architecture",
            "x86_64",
            *[f"--depends={dep}" for dep in RPM_DEPENDS],
            "-p",
            str(rpm),
            ".",
        ]
    )
    shutil.rmtree(stage_dir, ignore_errors=True)
    for artifact in (tar, deb, rpm):
        if artifact.is_file():
            print(f"{artifact.name}: {artifact.stat().st_size} bytes")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--build", default="1")
    parser.add_argument("--bundle", default="build/linux")
    parser.add_argument("--out", default="dist")
    parser.add_argument("--no-package", action="store_true")
    args = parser.parse_args()
    package(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
