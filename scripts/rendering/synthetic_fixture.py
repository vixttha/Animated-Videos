from __future__ import annotations
import sys

import argparse
import binascii
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.render_chunk import parse_frames


def _chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)


def make_synthetic_png(frame: int, width: int = 640, height: int = 360) -> bytes:
    if frame < 1 or frame > 144 or width < 1 or height < 1:
        raise ValueError("invalid synthetic fixture dimensions or frame number")
    rows = []
    for y in range(height):
        row = bytearray()
        for x in range(width):
            row.extend(((x + frame) % 256, (y + frame * 2) % 256, (x + y + frame * 3) % 256))
        rows.append(b"\x00" + bytes(row))
    raw = b"".join(rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(raw, 6)) + _chunk(b"IEND", b"")


def render_synthetic_frames(frames: list[int], output_dir: Path, *, fail_after: int | None = None) -> list[Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if len(frames) != len(set(frames)) or any(type(frame) is not int or not 1 <= frame <= 144 for frame in frames):
        raise ValueError("synthetic frame list must be unique and within 1–144")
    written = []
    for index, frame in enumerate(sorted(frames), start=1):
        path = output_dir / f"frame_{frame:04d}.png"
        if path.exists() or path.is_symlink():
            raise ValueError(f"refusing to overwrite synthetic frame {frame}")
        path.write_bytes(make_synthetic_png(frame))
        written.append(path)
        if fail_after is not None and index >= fail_after:
            raise RuntimeError("injected synthetic worker interruption")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate non-creative deterministic PNG fixtures for distributed workflow tests.")
    parser.add_argument("--frames", required=True)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--fail-after", type=int)
    args = parser.parse_args()
    written = render_synthetic_frames(parse_frames(args.frames), args.output_dir, fail_after=args.fail_after)
    print(f"synthetic fixture frames written: {len(written)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
