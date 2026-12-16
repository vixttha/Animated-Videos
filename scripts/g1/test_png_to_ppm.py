from __future__ import annotations

import binascii
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from png_to_ppm import convert_png_to_ppm, decode_png_rgb8

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else b if pb <= pc else c


def _make_png(rows: list[bytes], width: int, filters: list[int], *, color_type: int = 2, interlace: int = 0) -> bytes:
    row_bytes = width * 3
    raw = bytearray()
    previous = bytes(row_bytes)
    for row, filter_type in zip(rows, filters, strict=True):
        filtered = bytearray(row_bytes)
        for i, value in enumerate(row):
            left = row[i - 3] if i >= 3 else 0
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
            filtered[i] = (value - predictor) & 0xFF
        raw.append(filter_type)
        raw.extend(filtered)
        previous = row
    height = len(rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, interlace)
    return PNG_SIGNATURE + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(bytes(raw))) + _chunk(b"IEND", b"")


class PngToPpmTests(unittest.TestCase):
    def setUp(self):
        self.width = 5
        self.rows = [bytes((row * 47 + col * 19 + channel * 61) & 0xFF for col in range(self.width) for channel in range(3)) for row in range(5)]
        self.png = _make_png(self.rows, self.width, [0, 1, 2, 3, 4])
        self.expected_rgb = b"".join(self.rows)

    def test_all_five_png_filters_reconstruct_exact_rgb(self):
        width, height, rgb = decode_png_rgb8(self.png)
        self.assertEqual((width, height), (5, 5))
        self.assertEqual(rgb, self.expected_rgb)

    def test_ppm_intermediate_is_canonical_and_lossless(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "frame.png"
            destination = Path(directory) / "frame.ppm"
            source.write_bytes(self.png)
            info = convert_png_to_ppm(source, destination, expected_size=(5, 5))
            data = destination.read_bytes()
            header = b"P6\n5 5\n255\n"
            self.assertEqual(data[:len(header)], header)
            self.assertEqual(data[len(header):], self.expected_rgb)
            self.assertEqual(info, {"width": 5, "height": 5, "pixel_bytes": 75, "ppm_bytes": len(data)})
            self.assertFalse(destination.with_name(destination.name + ".tmp").exists())

    def test_rejects_crc_mismatch(self):
        damaged = bytearray(self.png)
        idat = damaged.index(b"IDAT")
        damaged[idat + 4] ^= 0x01
        with self.assertRaisesRegex(ValueError, "CRC mismatch"):
            decode_png_rgb8(bytes(damaged))

    def test_rejects_non_rgb_profile(self):
        png = _make_png(self.rows, self.width, [0, 1, 2, 3, 4], color_type=6)
        with self.assertRaisesRegex(ValueError, "Unsupported PNG profile"):
            decode_png_rgb8(png)

    def test_rejects_interlaced_profile(self):
        png = _make_png(self.rows, self.width, [0, 1, 2, 3, 4], interlace=1)
        with self.assertRaisesRegex(ValueError, "Unsupported PNG profile"):
            decode_png_rgb8(png)

    def test_rejects_invalid_row_filter(self):
        bad_raw = b"\x05" + self.rows[0]
        ihdr = struct.pack(">IIBBBBB", self.width, 1, 8, 2, 0, 0, 0)
        bad_png = PNG_SIGNATURE + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(bad_raw)) + _chunk(b"IEND", b"")
        with self.assertRaisesRegex(ValueError, "row filter"):
            decode_png_rgb8(bad_png)

    def test_accepts_optional_truecolor_palette_chunk(self):
        ihdr = struct.pack(">IIBBBBB", self.width, len(self.rows), 8, 2, 0, 0, 0)
        encoded = _make_png(self.rows, self.width, [0, 1, 2, 3, 4])
        idat_pos = encoded.index(b"IDAT")
        idat_length = struct.unpack_from(">I", encoded, idat_pos - 4)[0]
        compressed = encoded[idat_pos + 4:idat_pos + 4 + idat_length]
        png = PNG_SIGNATURE + _chunk(b"IHDR", ihdr) + _chunk(b"PLTE", b"\x00\x00\x00") + _chunk(b"IDAT", compressed) + _chunk(b"IEND", b"")
        self.assertEqual(decode_png_rgb8(png)[2], self.expected_rgb)

    def test_accepts_consecutive_split_idat_chunks(self):
        ihdr = struct.pack(">IIBBBBB", self.width, len(self.rows), 8, 2, 0, 0, 0)
        encoded = _make_png(self.rows, self.width, [0, 1, 2, 3, 4])
        idat_pos = encoded.index(b"IDAT")
        idat_length = struct.unpack_from(">I", encoded, idat_pos - 4)[0]
        compressed = encoded[idat_pos + 4:idat_pos + 4 + idat_length]
        split = len(compressed) // 2
        png = PNG_SIGNATURE + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", compressed[:split]) + _chunk(b"IDAT", compressed[split:]) + _chunk(b"IEND", b"")
        self.assertEqual(decode_png_rgb8(png)[2], self.expected_rgb)

    def test_rejects_transparency_metadata(self):
        ihdr = struct.pack(">IIBBBBB", self.width, len(self.rows), 8, 2, 0, 0, 0)
        compressed = zlib.compress(b"".join(bytes([0]) + row for row in self.rows))
        png = PNG_SIGNATURE + _chunk(b"IHDR", ihdr) + _chunk(b"tRNS", b"\x00\x00\x00\x00\x00\x00") + _chunk(b"IDAT", compressed) + _chunk(b"IEND", b"")
        with self.assertRaisesRegex(ValueError, "transparency metadata"):
            decode_png_rgb8(png)

    def test_g1_profile_640x360_decodes(self):
        width, height = 640, 360
        rows = [bytes((x * 3 + y * 5 + c * 71) & 0xFF for x in range(width) for c in range(3)) for y in range(height)]
        png = _make_png(rows, width, [y % 5 for y in range(height)])
        decoded_width, decoded_height, rgb = decode_png_rgb8(png, expected_size=(640, 360))
        self.assertEqual((decoded_width, decoded_height), (640, 360))
        self.assertEqual(len(rgb), 640 * 360 * 3)
        self.assertEqual(rgb, b"".join(rows))

    def test_rejects_dimension_mismatch(self):
        with self.assertRaisesRegex(ValueError, "dimensions mismatch"):
            decode_png_rgb8(self.png, expected_size=(640, 360))

    def test_rejects_trailing_bytes(self):
        with self.assertRaisesRegex(ValueError, "trailing bytes"):
            decode_png_rgb8(self.png + b"x")

    def test_rejects_truncated_png(self):
        with self.assertRaises(ValueError):
            decode_png_rgb8(self.png[:-5])


if __name__ == "__main__":
    unittest.main()
