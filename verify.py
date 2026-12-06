#!/usr/bin/env python3
"""Verify the exact known-good original or hover-only Weylus CE binary."""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path

ORIGINAL = "8533329fdfc84802b3a7008f37ce23d1300783932d6f664546ebf04295b4be03"
PATCHED = "d140ff471b3c64ebd573d5591556d0a706341cb9faec5d92181f274fd71e19f2"

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    path = args.binary.expanduser()
    if not path.is_file():
        parser.error(f"File not found: {path}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"File:   {path}")
    print(f"SHA256: {digest}")
    if digest == ORIGINAL:
        print("Result: recognized tested original Weylus CE binary")
        return 0
    if digest == PATCHED:
        print("Result: recognized tested hover-only patched binary")
        return 0
    print("Result: UNKNOWN binary; this project has not verified it")
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
