"""Strict, standard-library PNG RGB8 to PPM P6 conversion for G1.

The original PNG remains the authoritative render output. PPM files are
lossless, disposable FFmpeg input intermediates. The Python standard-library
zlib module is used; no third-party Python package or FFmpeg zlib library is
introduced.
"""
from __future__ import annotations

import binascii
import struct
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_DIMENSION = 8192
MAX_PIXELS = 16_777_216


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png_rgb8(data: bytes, *, expected_size: tuple[int, int] | None = None) -> tuple[int, int, bytes]:
    """Decode a non-interlaced, 8-bit truecolor RGB PNG and verify every chunk CRC."""
    if not isinstance(data, bytes) or not data.startswith(PNG_SIGNATURE):
        raise ValueError("Invalid PNG signature")

    pos = len(PNG_SIGNATURE)
    ihdr: tuple[int, int, int, int, int, int, int] | None = None
    idat_parts: list[bytes] = []
    saw_idat = False
    idat_closed = False
    saw_plte = False
    saw_iend = False

    while pos < len(data):
        if pos + 12 > len(data):
            raise ValueError("Truncated PNG chunk header")
        length = struct.unpack_from(">I", data, pos)[0]
        kind = data[pos + 4:pos + 8]
        start = pos + 8
        end = start + length
        if end + 4 > len(data):
            raise ValueError("Truncated PNG chunk payload")
        payload = data[start:end]
        expected_crc = struct.unpack_from(">I", data, end)[0]
        actual_crc = binascii.crc32(kind + payload) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise ValueError(f"PNG CRC mismatch in {kind!r}")

        if ihdr is None and kind != b"IHDR":
            raise ValueError("IHDR must be the first PNG chunk")

        if kind == b"IHDR":
            if ihdr is not None or pos != len(PNG_SIGNATURE) or length != 13:
                raise ValueError("Invalid or duplicate PNG IHDR")
            ihdr = struct.unpack(">IIBBBBB", payload)
        elif kind == b"PLTE":
            if saw_plte or saw_idat or not (3 <= length <= 768) or length % 3:
                raise ValueError("Invalid or misplaced PNG PLTE chunk")
            saw_plte = True
        elif kind == b"tRNS":
            raise ValueError("PNG transparency metadata cannot be represented by RGB PPM")
        elif kind == b"IDAT":
            if idat_closed:
                raise ValueError("PNG IDAT chunks must be consecutive")
            saw_idat = True
            idat_parts.append(payload)
        elif kind == b"IEND":
            if length != 0 or not saw_idat:
                raise ValueError("Invalid PNG IEND or missing IDAT")
            saw_iend = True
            pos = end + 4
            break
        else:
            if saw_idat:
                idat_closed = True
            if kind and not (kind[0] & 0x20):
                raise ValueError(f"Unsupported critical PNG chunk: {kind!r}")

        if kind != b"IDAT" and saw_idat and kind != b"IEND":
            idat_closed = True
        pos = end + 4

    if ihdr is None or not saw_iend or pos != len(data):
        raise ValueError("PNG is incomplete or has trailing bytes")

    width, height, bit_depth, color_type, compression, filtering, interlace = ihdr
    if width <= 0 or height <= 0 or width > MAX_DIMENSION or height > MAX_DIMENSION or width * height > MAX_PIXELS:
        raise ValueError("PNG dimensions exceed the supported safety bounds")
    if (bit_depth, color_type, compression, filtering, interlace) != (8, 2, 0, 0, 0):
        raise ValueError(f"Unsupported PNG profile: {ihdr}")
    if expected_size is not None and (width, height) != expected_size:
        raise ValueError(f"PNG dimensions mismatch: {(width, height)} != {expected_size}")

    row_bytes = width * 3
    expected_raw_size = height * (row_bytes + 1)
    compressed = b"".join(idat_parts)
    inflater = zlib.decompressobj()
    try:
        raw = inflater.decompress(compressed) + inflater.flush()
    except zlib.error as exc:
        raise ValueError(f"PNG DEFLATE stream is invalid: {exc}") from exc
    if not inflater.eof or inflater.unused_data or inflater.unconsumed_tail:
        raise ValueError("PNG DEFLATE stream is incomplete or contains trailing data")
    if len(raw) != expected_raw_size:
        raise ValueError(f"PNG decoded byte count mismatch: {len(raw)} != {expected_raw_size}")

    pixels = bytearray(height * row_bytes)
    previous = bytearray(row_bytes)
    source_offset = 0
    for y in range(height):
        filter_type = raw[source_offset]
        source_offset += 1
        filtered = raw[source_offset:source_offset + row_bytes]
        source_offset += row_bytes
        if filter_type not in (0, 1, 2, 3, 4):
            raise ValueError(f"Unsupported PNG row filter: {filter_type}")

        reconstructed = bytearray(row_bytes)
        for i, value in enumerate(filtered):
            left = reconstructed[i - 3] if i >= 3 else 0
            up = previous[i]
            upper_left = previous[i - 3] if i >= 3 else 0
            if filter_type == 0:
                predictor = 0
            elif filter_type == 1:
                predictor = left
            elif filter_type == 2:
                predictor = up
            elif filter_type == 3:
                predictor = (left + up) // 2
            else:
                predictor = _paeth(left, up, upper_left)
            reconstructed[i] = (value + predictor) & 0xFF

        start = y * row_bytes
        pixels[start:start + row_bytes] = reconstructed
        previous = reconstructed

    return width, height, bytes(pixels)


def convert_png_to_ppm(
    source: Path,
    destination: Path,
    *,
    expected_size: tuple[int, int] | None = None,
) -> dict[str, int]:
    """Write a canonical P6 PPM and verify its payload exactly matches decoded RGB."""
    width, height, rgb = decode_png_rgb8(source.read_bytes(), expected_size=expected_size)
    header = f"P6\n{width} {height}\n255\n".encode("ascii")
    payload = header + rgb
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        temporary.write_bytes(payload)
        written = temporary.read_bytes()
        if not written.startswith(header) or written[len(header):] != rgb:
            raise RuntimeError("PPM intermediate failed exact RGB preservation check")
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return {"width": width, "height": height, "pixel_bytes": len(rgb), "ppm_bytes": len(payload)}
