#!/usr/bin/env python3
"""Package a Flet Windows bundle as a portable zip plus an Inno Setup installer.

Usage (CI):
    python scripts/package_windows.py --version 2.0.0 --build 3 \
        --bundle build/windows --out dist

An MSI/MSIX is deliberately not faked: Flet 1.1.4 has no MSI/MSIX producer,
and an MSI alone would not remove SmartScreen's "unknown publisher" warning.
Authenticode signing is a separate, optional CI step (see docs/windows-signing.md).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

APP = "remade-ffmpeg"
PRODUCT = "Remade FFmpeg"
PUBLISHER = "Kiri Research Labs"
APP_ID = "9C3B7D5A-2F14-4A77-9F0E-6C5B8A1D3E42"

ISS_TEMPLATE = """[Setup]
AppId={app_id}
AppName={product}
AppVersion={version}
AppVerName={product} {version}
AppPublisher={publisher}
AppPublisherURL=https://github.com/Nwokike/FFmpeg-rs
AppSupportURL=https://github.com/Nwokike/FFmpeg-rs/issues
AppUpdatesURL=https://github.com/Nwokike/FFmpeg-rs/releases
AppCopyright=Copyright (C) 2026 {publisher}
DefaultDirName={{autopf}}\\{product}
DefaultGroupName={product}
DisableProgramGroupPage=yes
OutputDir={output_dir}
OutputBaseFilename={installer_name}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
{setup_icon}
UninstallDisplayIcon={{app}}\\{exe_path}
CloseApplications=yes
AppMutex=REMADE_FFMPEG_MUTEX

[Files]
Source: "{source}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{{group}}\\{product}"; Filename: "{{app}}\\{exe_path}"
Name: "{{autodesktop}}\\{product}"; Filename: "{{app}}\\{exe_path}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked
"""


def _find_exe(bundle: Path) -> Path:
    for candidate in (APP, PRODUCT, "ffmpeg"):
        path = bundle / f"{candidate}.exe"
        if path.is_file():
            return path.relative_to(bundle)
    for path in bundle.rglob("*.exe"):
        return path.relative_to(bundle)
    raise SystemExit(f"no executable found in {bundle}")


def _find_iscc() -> str | None:
    env = os.environ.get("INNO_SETUP_ISCC")
    if env and Path(env).is_file():
        return env
    candidates = [
        Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which("ISCC") or shutil.which("iscc")


def _make_ico(root: Path, out: Path) -> Path | None:
    icon = root / "src" / "assets" / "icon.png"
    if not icon.is_file():
        return None
    try:
        from PIL import Image
    except ImportError:
        return None
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.open(icon).save(out, format="ICO", sizes=[(256, 256), (64, 64), (48, 48), (32, 32)])
    return out


def package(args: argparse.Namespace) -> None:
    root = Path(__file__).resolve().parents[1]
    bundle = Path(args.bundle).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    exe_path = str(_find_exe(bundle)).replace("/", "\\")

    portable = out / f"{APP}-{args.version}-windows-x64-portable.zip"
    with zipfile.ZipFile(portable, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in bundle.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(bundle))

    import tempfile

    work = Path(tempfile.mkdtemp(prefix=f"{APP}-windows-"))
    icon = _make_ico(root, work / "installer.ico")
    installer_name = f"RemadeFFmpeg-{args.version}-windows-x64-setup"
    iss_path = work / "installer.iss"
    iss_path.write_text(
        ISS_TEMPLATE.format(
            app_id="{{" + APP_ID + "}",
            product=PRODUCT,
            version=args.version,
            publisher=PUBLISHER,
            output_dir=str(out),
            installer_name=installer_name,
            setup_icon=f"SetupIconFile={icon}" if icon else "",
            source=str(bundle),
            exe_path=exe_path,
        ),
        encoding="utf-8",
    )

    iscc = _find_iscc()
    if args.no_package:
        print(f"wrote {iss_path} and {portable}")
        return
    if iscc is None:
        raise SystemExit("Inno Setup (ISCC.exe) not found. Install it or set INNO_SETUP_ISCC.")
    subprocess.run([iscc, str(iss_path)], check=True)
    installer = out / f"{installer_name}.exe"
    if not installer.is_file():
        raise SystemExit(f"installer was not produced: {installer}")
    print(f"{portable.name}: {portable.stat().st_size} bytes")
    print(f"{installer.name}: {installer.stat().st_size} bytes")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--build", default="1")
    parser.add_argument("--bundle", default="build/windows")
    parser.add_argument("--out", default="dist")
    parser.add_argument("--no-package", action="store_true")
    args = parser.parse_args()
    package(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
