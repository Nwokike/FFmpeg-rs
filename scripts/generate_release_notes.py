"""Generate the GitHub release body from the shipped update feed."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from core.constants import APP_NAME  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--build", required=True)
    parser.add_argument("--output", default="release_notes.md")
    args = parser.parse_args()

    feed = json.loads((ROOT / "version.json").read_text(encoding="utf-8"))
    if str(feed["version"]) != args.version:
        raise SystemExit(f"version.json is {feed['version']}, requested {args.version}")
    if str(feed["build_number"]) != str(args.build):
        raise SystemExit(f"version.json build is {feed['build_number']}, requested {args.build}")

    body = (
        f"# {APP_NAME} {args.version} (build {args.build})\n\n"
        f"{feed['release_notes'].strip()}\n\n"
        f"Full changelog: https://github.com/Nwokike/FFmpeg-rs/commits/v{args.version}\n"
    )
    Path(args.output).write_text(body, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
