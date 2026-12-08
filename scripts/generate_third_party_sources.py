#!/usr/bin/env python3
"""Generate THIRD-PARTY-SOURCES.md from the pinned manifests.

The inventory is derived, never hand-maintained:
* Python direct dependencies come from pyproject.toml.
* Rust crates and their licenses come from `cargo metadata --locked`.
* The engine pin and ABIs come from the manifests.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from core.constants import (  # noqa: E402
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    CONTACT_EMAIL,
    DISCLAIMER,
    ENGINE_DISTRIBUTION,
    ENGINE_UPSTREAM,
    ENGINE_VERSION,
    GITHUB_RELEASES,
    GITHUB_REPO,
    PATENT_NOTICE,
)


def _load_pyproject() -> dict:
    with (ROOT / "pyproject.toml").open("rb") as handle:
        return tomllib.load(handle)


def _dep_name(requirement: str) -> str:
    for separator in ("==", ">=", "~=", "<=", "!=", ">", "<", "["):
        if separator in requirement:
            return requirement.split(separator, 1)[0].strip()
    return requirement.strip()


def _dist_license(name: str) -> tuple[str, str]:
    try:
        import importlib.metadata as metadata

        meta = metadata.metadata(name)
        version = meta.get("Version", "")
        license_name = (
            meta.get("License-Expression") or meta.get("License") or "See package metadata"
        )
        return (version, license_name)
    except Exception:
        return ("", "See package metadata")


def _rust_packages() -> list[dict]:
    command = [
        "cargo",
        "metadata",
        "--locked",
        "--format-version",
        "1",
        "--manifest-path",
        str(ROOT / "native" / "Cargo.toml"),
    ]
    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
    except OSError:
        return []
    except subprocess.CalledProcessError:
        return []
    data = json.loads(result.stdout)
    packages = []
    for package in data.get("packages", []):
        if package.get("name") == "remade-ffmpeg-pyo3":
            continue
        packages.append(
            {
                "name": package.get("name", ""),
                "version": package.get("version", ""),
                "license": package.get("license") or "See crate metadata",
                "repository": package.get("repository") or "",
            }
        )
    packages.sort(key=lambda item: (item["name"].lower(), item["version"]))
    return packages


def _python_packages(dependencies: list[str]) -> list[dict]:
    rows = []
    for requirement in dependencies:
        name = _dep_name(requirement)
        version, license_name = _dist_license(name)
        rows.append(
            {
                "name": name,
                "requirement": requirement,
                "version": version,
                "license": license_name,
            }
        )
    return rows


def _table(headers: list[str], rows: list[list[str]]) -> list[str]:
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
    ]
    lines.extend("| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |" for row in rows)
    return lines


def build() -> str:
    pyproject = _load_pyproject()
    dependencies = pyproject["project"]["dependencies"]
    abis = pyproject["tool"]["flet"]["android"]["target_arch"]
    python_version = pyproject["project"]["requires-python"].removeprefix(">=")

    lines = [
        f"# Third-Party Sources — {APP_NAME} v{APP_VERSION} (Build {APP_BUILD_NUMBER})",
        "",
        "This application uses Remade FFmpeg under the Apache License 2.0.",
        "",
        "## Source availability",
        "",
        "Complete source for this application, its PyO3 bindings, the Mobile Forge",
        "recipe and build scripts is available at:",
        "",
        f"- Tree: {GITHUB_REPO}/tree/v{APP_VERSION}/",
        f"- Releases: {GITHUB_RELEASES}",
        "",
        "This material remains available for at least three years from each release",
        f"date. Source requests: {CONTACT_EMAIL}",
        "",
        "## Engine",
        "",
    ]
    lines += _table(
        ["Component", "Version", "License", "Upstream"],
        [
            [
                "Remade FFmpeg (`remade-ffmpeg`, library `rff`)",
                ENGINE_VERSION,
                "Apache-2.0",
                ENGINE_UPSTREAM,
            ],
            [
                f"PyO3 bindings (`{ENGINE_DISTRIBUTION}`)",
                ENGINE_VERSION,
                "Apache-2.0",
                GITHUB_REPO,
            ],
        ],
    )
    lines += [
        "",
        "## Native Android wheel",
        "",
    ]
    lines += _table(
        ["Artifact", "Python", "ABIs", "License"],
        [
            [
                ENGINE_DISTRIBUTION,
                f"{python_version} (cp{python_version.replace('.', '')})",
                ", ".join(abis),
                "Apache-2.0",
            ]
        ],
    )
    lines += ["", "## Python dependencies", ""]
    lines += _table(
        ["Package", "Requirement", "Installed", "License"],
        [
            [
                row["name"],
                row["requirement"],
                row["version"] or "-",
                row["license"],
            ]
            for row in _python_packages(dependencies)
        ],
    )
    lines += ["", "## Rust dependencies", ""]
    rust = _rust_packages()
    if rust:
        lines += _table(
            ["Crate", "Version", "License", "Repository"],
            [
                [
                    row["name"],
                    row["version"],
                    row["license"],
                    row["repository"] or "-",
                ]
                for row in rust
            ],
        )
    else:
        lines.append(
            "`cargo metadata` was unavailable; the complete locked crate set and "
            "versions are in `native/Cargo.lock`."
        )
    lines += [
        "",
        "## Patent notice",
        "",
        PATENT_NOTICE,
        "",
        "## License texts",
        "",
        "Full texts are in `LICENSES/`, mirrored in `src/LICENSES/`, and shown in",
        "the app under Open-source licenses.",
        "",
        "## Disclaimer",
        "",
        DISCLAIMER,
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail instead of writing when the checked-in file is stale",
    )
    args = parser.parse_args()
    output = build()
    target = ROOT / "THIRD-PARTY-SOURCES.md"
    if args.check:
        current = target.read_text(encoding="utf-8") if target.is_file() else ""
        if current != output:
            print("THIRD-PARTY-SOURCES.md is stale; regenerate it.", file=sys.stderr)
            return 1
        return 0
    target.write_text(output, encoding="utf-8")
    print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
