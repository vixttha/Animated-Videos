"""Validate FFmpeg's reported LGPL license without relying on line wrapping."""
from __future__ import annotations

import argparse
from pathlib import Path


def validate_license_text(text: str) -> str:
    normalized = " ".join(text.split())
    lowered = normalized.lower()
    if "nonfree parts compiled in" in lowered or "not legally redistributable" in lowered:
        raise ValueError("FFmpeg reports nonfree components")
    if "gnu general public license" in lowered:
        raise ValueError("FFmpeg reports GPL rather than an LGPL-only build")
    if "gnu lesser general public license" not in lowered:
        raise ValueError("FFmpeg did not report the expected LGPL license")
    return normalized


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("license_file")
    args = parser.parse_args()
    try:
        normalized = validate_license_text(Path(args.license_file).read_text(encoding="utf-8"))
    except ValueError as exc:
        parser.error(str(exc))
    lowered = normalized.lower()
    if "version 2.1" not in lowered and "version 3" not in lowered:
        parser.error("FFmpeg LGPL version is not an approved LGPL 2.1-or-later declaration")
    print("FFmpeg license verified: LGPL 2.1-or-later; no GPL or nonfree declaration.")


if __name__ == "__main__":
    main()
