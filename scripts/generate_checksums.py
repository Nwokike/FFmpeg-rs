#!/usr/bin/env python3
"""Write SHA256SUMS.txt for release artifacts."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

SKIP = {"SHA256SUMS.txt"}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="*", default=["dist"])
    args = parser.parse_args()
    roots = [Path(arg) for arg in args.roots] or [Path("dist")]
    artifacts: list[Path] = []
    for root in roots:
        if root.is_file():
            artifacts.append(root)
        elif root.is_dir():
            artifacts.extend(
                path
                for path in sorted(root.rglob("*"))
                if path.is_file()
                and path.name not in SKIP
                and not path.name.endswith(".iss")
                and path.suffix.lower()
                in {".apk", ".aab", ".zip", ".exe", ".deb", ".rpm", ".gz", ".whl", ".md"}
            )
    artifacts = sorted(set(artifacts))
    out = roots[0] / "SHA256SUMS.txt" if roots[0].is_dir() else Path("SHA256SUMS.txt")
    lines = [f"{digest(path)}  {path.name}" for path in artifacts]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
