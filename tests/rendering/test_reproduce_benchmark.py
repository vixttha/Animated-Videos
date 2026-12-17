from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.reproduce_benchmark import compare_hash_maps
from scripts.rendering.render_fingerprints import compare_perceptual_hash_maps, perceptual_hash_png
from scripts.rendering.synthetic_fixture import make_synthetic_png


class CleanReproductionTests(unittest.TestCase):
    def test_exact_frame_hash_reproduction(self):
        expected = {"1": "a" * 64, "36": "b" * 64}
        self.assertTrue(compare_hash_maps(expected, dict(expected))["passed"])

    def test_perceptual_hash_is_stable_for_identical_pngs(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "frame.png"
            path.write_bytes(make_synthetic_png(12, width=64, height=64))
            first = perceptual_hash_png(path)
            second = perceptual_hash_png(path)
            self.assertEqual(len(first), 16)
            self.assertEqual(first, second)

    def test_perceptual_comparison_allows_small_host_variation(self):
        expected = {"1": "0000000000000000"}
        one_bit = {"1": "0000000000000001"}
        far = {"1": "ffffffffffffffff"}
        self.assertTrue(compare_perceptual_hash_maps(expected, one_bit)["passed"])
        self.assertFalse(compare_perceptual_hash_maps(expected, far)["passed"])

    def test_missing_unexpected_and_changed_frames_fail(self):
        expected = {"1": "a" * 64, "2": "b" * 64}
        actual = {"1": "c" * 64, "3": "d" * 64}
        result = compare_hash_maps(expected, actual)
        self.assertFalse(result["passed"])
        self.assertEqual(result["missing_frames"], ["2"])
        self.assertEqual(result["unexpected_frames"], ["3"])
        self.assertEqual(result["mismatched_frames"], ["1"])


if __name__ == "__main__":
    unittest.main()
