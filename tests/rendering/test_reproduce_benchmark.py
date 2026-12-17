from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.reproduce_benchmark import compare_hash_maps


class CleanReproductionTests(unittest.TestCase):
    def test_exact_frame_hash_reproduction(self):
        expected = {"1": "a" * 64, "36": "b" * 64}
        self.assertTrue(compare_hash_maps(expected, dict(expected))["passed"])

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
