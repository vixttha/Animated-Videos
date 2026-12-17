from __future__ import annotations

import binascii
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.frame_inventory import scan_inventory, inspect_frame, plan_recovery


def chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)


def png(width: int, height: int) -> bytes:
    row = bytes((index * 31) & 0xFF for index in range(width * 3))
    raw = b"".join(b"\x00" + row for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class FrameInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.frames = self.root / "frames"
        self.frames.mkdir()
        (self.frames / "frame_0001.png").write_bytes(png(8, 8))
        (self.frames / "frame_0002.png").write_bytes(png(8, 8))
        self.fingerprints = {
            "job_fingerprint": "a" * 64,
            "scene_fingerprint": "b" * 64,
            "settings_fingerprint": "c" * 64,
            "profile": "preview",
            "expected_size": (8, 8),
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_inspect_frame_decodes_pixels_and_recomputes_sha256(self):
        receipt = inspect_frame(self.frames / "frame_0001.png", 1, (8, 8))
        self.assertTrue(receipt["valid"])
        self.assertEqual(receipt["width"], 8)
        self.assertEqual(len(receipt["sha256"]), 64)

    def test_scan_inventory_uses_actual_files(self):
        inventory = scan_inventory(self.frames, [1, 2, 3], **self.fingerprints)
        self.assertEqual([item["frame"] for item in inventory["frames"]], [1, 2])
        self.assertEqual(inventory["missing_frames"], [3])

    def test_recovery_schedules_only_missing_or_invalid_frames(self):
        inventory = scan_inventory(self.frames, [1, 2, 3], **self.fingerprints)
        recovery = plan_recovery(inventory, [1, 2, 3], **self.fingerprints)
        self.assertEqual(recovery["retain_frames"], [1, 2])
        self.assertEqual(recovery["render_frames"], [3])

    def test_changed_bytes_are_not_trusted_from_old_inventory(self):
        inventory = scan_inventory(self.frames, [1, 2], **self.fingerprints)
        (self.frames / "frame_0001.png").write_bytes(b"not a png")
        recovery = plan_recovery(inventory, [1, 2], **self.fingerprints, output_dir=self.frames)
        self.assertEqual(recovery["render_frames"], [1])

    def test_stale_scene_or_settings_fingerprint_invalidates_inventory(self):
        inventory = scan_inventory(self.frames, [1, 2], **self.fingerprints)
        changed = dict(self.fingerprints)
        changed["scene_fingerprint"] = "d" * 64
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            plan_recovery(inventory, [1, 2], **changed)

    def test_rejects_unexpected_files_and_oversized_pngs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "unexpected.txt").write_text("not a frame")
            with self.assertRaisesRegex(ValueError, "unexpected entries"):
                scan_inventory(root, [1], job_fingerprint="j", scene_fingerprint="s", settings_fingerprint="t", profile="preview", expected_size=(8, 8))

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "frame_0001.png"
            path.write_bytes(b"\\x89PNG\\r\\n\\x1a\\n" + b"x" * (64 * 1024 * 1024))
            with self.assertRaisesRegex(ValueError, "64 MiB"):
                inspect_frame(path, 1, (8, 8))

    def test_corrupt_png_is_rejected(self):
        (self.frames / "frame_0003.png").write_bytes(png(8, 8)[:-4])
        with self.assertRaises(ValueError):
            inspect_frame(self.frames / "frame_0003.png", 3, (8, 8))

    def test_wrong_dimensions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "dimensions"):
            inspect_frame(self.frames / "frame_0001.png", 1, (16, 16))

    def test_symlinked_output_root_is_rejected(self):
        external = self.root / "external"
        external.mkdir()
        link = self.root / "linked-frames"
        link.symlink_to(external, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            scan_inventory(link, [1], **self.fingerprints)

    def test_tampered_inventory_duplicate_receipts_are_rejected(self):
        inventory = scan_inventory(self.frames, [1, 2], **self.fingerprints)
        inventory["frames"].append(dict(inventory["frames"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            plan_recovery(inventory, [1, 2], **self.fingerprints)

    def test_symlinked_frame_is_rejected(self):
        outside = self.root / "outside.png"
        outside.write_bytes(png(8, 8))
        link = self.frames / "frame_0003.png"
        link.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "symlink"):
            inspect_frame(link, 3, (8, 8))


if __name__ == "__main__":
    unittest.main()
