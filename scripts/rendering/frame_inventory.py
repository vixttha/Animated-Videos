from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.g1.png_to_ppm import decode_png_rgb8


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_frame(path: Path, frame_number: int, expected_size: tuple[int, int]) -> dict[str, Any]:
    path = Path(path)
    if path.is_symlink():
        raise ValueError("frame path must not be a symlink")
    if not path.is_file() or path.suffix.lower() != ".png":
        raise ValueError("frame must be an existing regular PNG file")
    expected_name = f"frame_{frame_number:04d}.png"
    if path.name != expected_name:
        raise ValueError(f"frame filename mismatch: expected {expected_name}")
    size_bytes = path.stat().st_size
    if size_bytes < 64 or size_bytes > 64 * 1024 * 1024:
        raise ValueError("frame PNG size is outside the 64 MiB safety bound")
    data = path.read_bytes()
    width, height, pixels = decode_png_rgb8(data, expected_size=expected_size)
    return {
        "frame": frame_number,
        "valid": True,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size_bytes": len(data),
        "width": width,
        "height": height,
        "decoded_rgb_bytes": len(pixels),
    }


def scan_inventory(
    output_dir: Path,
    expected_frames: list[int],
    *,
    job_fingerprint: str,
    scene_fingerprint: str,
    settings_fingerprint: str,
    profile: str,
    expected_size: tuple[int, int],
) -> dict[str, Any]:
    raw_root = Path(output_dir)
    if raw_root.is_symlink():
        raise ValueError("output directory must not be a symlink")
    root = raw_root.resolve()
    if not root.is_dir():
        raise ValueError("output directory must be a real directory")
    if len(expected_frames) != len(set(expected_frames)) or any(type(frame) is not int or frame < 1 for frame in expected_frames):
        raise ValueError("expected frames must be unique positive integers")
    expected_names = {f"frame_{frame:04d}.png" for frame in expected_frames}
    unexpected = sorted(item.name for item in root.iterdir() if item.name not in expected_names)
    if unexpected:
        raise ValueError(f"frame output directory contains unexpected entries: {unexpected}")
    records = []
    missing = []
    invalid = []
    for frame in sorted(expected_frames):
        path = root / f"frame_{frame:04d}.png"
        if not path.exists() and not path.is_symlink():
            missing.append(frame)
            continue
        try:
            receipt = inspect_frame(path, frame, expected_size)
        except (OSError, ValueError):
            invalid.append(frame)
            continue
        records.append(receipt)
    return {
        "schema_version": "1.0.0",
        "job_fingerprint": job_fingerprint,
        "scene_fingerprint": scene_fingerprint,
        "settings_fingerprint": settings_fingerprint,
        "profile": profile,
        "expected_size": list(expected_size),
        "frames": records,
        "missing_frames": missing,
        "invalid_frames": invalid,
        "_output_dir": str(root),
    }


def plan_recovery(
    inventory: dict[str, Any],
    expected_frames: list[int],
    *,
    job_fingerprint: str,
    scene_fingerprint: str,
    settings_fingerprint: str,
    profile: str,
    expected_size: tuple[int, int],
    output_dir: Path | None = None,
) -> dict[str, Any]:
    for key, value in (
        ("job_fingerprint", job_fingerprint),
        ("scene_fingerprint", scene_fingerprint),
        ("settings_fingerprint", settings_fingerprint),
        ("profile", profile),
        ("expected_size", list(expected_size)),
    ):
        if inventory.get(key) != value:
            raise ValueError(f"inventory fingerprint/profile mismatch: {key}")
    raw_root = Path(output_dir or inventory.get("_output_dir", ""))
    if raw_root.is_symlink():
        raise ValueError("recovery output directory must not be a symlink")
    root = raw_root.resolve()
    if not root.is_dir():
        raise ValueError("recovery requires the actual frame output directory")
    expected = sorted(expected_frames)
    if len(expected) != len(set(expected)):
        raise ValueError("expected frames must be unique")
    frame_records = inventory.get("frames")
    if type(frame_records) is not list:
        raise ValueError("inventory frame records must be an array")
    recorded = {}
    for item in frame_records:
        if type(item) is not dict or type(item.get("frame")) is not int or item["frame"] in recorded:
            raise ValueError("inventory contains malformed or duplicate frame records")
        if item.get("valid") is not True or not isinstance(item.get("sha256"), str) or len(item["sha256"]) != 64:
            raise ValueError("inventory contains an invalid frame receipt")
        recorded[item["frame"]] = item
    retain = []
    render = []
    invalid = []
    for frame in expected:
        path = root / f"frame_{frame:04d}.png"
        previous = recorded.get(frame)
        try:
            current = inspect_frame(path, frame, expected_size)
        except (OSError, ValueError):
            render.append(frame)
            if previous is not None:
                invalid.append(frame)
            continue
        if previous is not None and previous.get("sha256") == current["sha256"] and previous.get("valid") is True:
            retain.append(frame)
        else:
            render.append(frame)
            invalid.append(frame)
    return {
        "retain_frames": retain,
        "render_frames": render,
        "invalid_frames": invalid,
        "expected_frame_count": len(expected),
    }


def write_inventory_atomic(inventory: dict[str, Any], destination: Path) -> None:
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    public = {key: value for key, value in inventory.items() if not key.startswith("_")}
    fd, temp_name = tempfile.mkstemp(prefix=destination.name + ".", suffix=".tmp", dir=destination.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(public, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, destination)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise
