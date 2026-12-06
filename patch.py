#!/usr/bin/env python3
"""Apply the tested hover-only patch to one exact Weylus CE Linux binary."""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
from pathlib import Path

EXPECTED_SHA256 = "8533329fdfc84802b3a7008f37ce23d1300783932d6f664546ebf04295b4be03"
PATCHED_SHA256 = "d140ff471b3c64ebd573d5591556d0a706341cb9faec5d92181f274fd71e19f2"
PATCHES = (
    (0xC78FD4, bytes.fromhex("c6 83 09 01 00 00 01"), b"\x90" * 7),
    (0xC78FF0, bytes.fromhex("e8 fb ed ff ff"), b"\x90" * 5),
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_patch(data: bytes) -> bytes:
    actual = sha256(data)
    if actual != EXPECTED_SHA256:
        raise ValueError(
            "Unsupported binary: SHA256 does not match the tested original.\n"
            f"Expected: {EXPECTED_SHA256}\nActual:   {actual}\n"
            "No changes were made. Do not force this patch onto another build."
        )

    patched = bytearray(data)
    for offset, expected, replacement in PATCHES:
        actual_bytes = data[offset : offset + len(expected)]
        if actual_bytes != expected:
            raise ValueError(f"Unexpected bytes at file offset 0x{offset:x}; refusing to patch.")
        patched[offset : offset + len(expected)] = replacement

    result = bytes(patched)
    result_hash = sha256(result)
    if result_hash != PATCHED_SHA256:
        raise RuntimeError(
            "Internal verification failed: patched hash differs from the known-good result.\n"
            f"Expected: {PATCHED_SHA256}\nActual:   {result_hash}"
        )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Path to the original Weylus CE binary")
    parser.add_argument("-o", "--output", type=Path, help="Output path (default: <input>.hover-only)")
    args = parser.parse_args()

    source = args.input.expanduser().resolve()
    if not source.is_file():
        parser.error(f"Input file does not exist: {source}")
    output = (args.output or source.with_name(source.name + ".hover-only")).expanduser().resolve()
    if source == output:
        parser.error("Input and output must be different files; the original is never modified in place.")
    if output.exists():
        parser.error(f"Output already exists: {output} (choose another path or move it first)")

    original = source.read_bytes()
    try:
        patched = apply_patch(original)
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(patched)
    output.chmod(output.stat().st_mode | 0o111)
    print(f"Patched copy created: {output}")
    print(f"SHA256: {sha256(patched)}")
    print("Original binary was not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
