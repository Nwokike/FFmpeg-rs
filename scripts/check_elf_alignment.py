#!/usr/bin/env python3
"""Fail when a shipped 64-bit ELF is not 16 KB page aligned.

Android 15+ devices can use 16 KB pages, and Google Play requires new apps to
support them. This reads the PT_LOAD program headers straight out of the shared
objects inside an APK/AAB; no external tools.
"""

from __future__ import annotations

import struct
import sys
import zipfile
from pathlib import Path

PT_LOAD = 1
PAGE_16K = 16 * 1024


def _alignments(data: bytes) -> tuple[int, list[int]]:
    if data[:4] != b"\x7fELF":
        raise ValueError("not an ELF file")
    elf_class = data[4]
    endian = "<" if data[5] == 1 else ">"
    if elf_class == 2:
        header = struct.unpack_from(endian + "HHIQQQIHHHHHH", data, 16)
        phoff, phentsize, phnum = header[4], header[8], header[9]
        align_offset = 48
        align_format = "Q"
    elif elf_class == 1:
        header = struct.unpack_from(endian + "HHIIIIIHHHHHH", data, 16)
        phoff, phentsize, phnum = header[4], header[8], header[9]
        align_offset = 28
        align_format = "I"
    else:
        raise ValueError(f"unknown ELF class {elf_class}")
    aligns = []
    for index in range(phnum):
        offset = phoff + index * phentsize
        p_type = struct.unpack_from(endian + "I", data, offset)[0]
        if p_type != PT_LOAD:
            continue
        align = struct.unpack_from(endian + align_format, data, offset + align_offset)[0]
        aligns.append(align)
    return elf_class, aligns


def check(path: Path) -> list[str]:
    failures = []
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.endswith(".so"):
                continue
            try:
                elf_class, aligns = _alignments(archive.read(name))
            except Exception as error:
                failures.append(f"{name}: cannot read ELF ({error})")
                continue
            if elf_class != 2:
                print(f"32-bit (reported, not gated): {name} align={aligns}")
                continue
            smallest = min(aligns) if aligns else 0
            if smallest < PAGE_16K:
                failures.append(f"{name}: PT_LOAD alignment {smallest} < {PAGE_16K}")
            else:
                print(f"ok: {name} align={smallest}")
    return failures


def main() -> int:
    if len(sys.argv) < 2:
        print(f"usage: {sys.argv[0]} <apk-or-aab> [...]", file=sys.stderr)
        return 2
    failed = False
    for argument in sys.argv[1:]:
        path = Path(argument)
        print(f"== {path}")
        failures = check(path)
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        failed = failed or bool(failures)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
