from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.finalize import estimate_recovery_seconds


class RecoveryBudgetTests(unittest.TestCase):
    def test_full_film_recovery_uses_benchmark_and_measured_frame_ceiling(self):
        estimate = estimate_recovery_seconds(144, 3150.0, [22.5, 21.8])
        self.assertEqual(estimate, 4860.0)

    def test_zero_recovery_has_zero_cost(self):
        self.assertEqual(estimate_recovery_seconds(0, 3150.0, []), 0.0)

    def test_missing_benchmark_or_out_of_range_recovery_is_rejected(self):
        with self.assertRaises(ValueError):
            estimate_recovery_seconds(144, 0.0, [])
        with self.assertRaises(ValueError):
            estimate_recovery_seconds(145, 3150.0, [])
        with self.assertRaises(ValueError):
            estimate_recovery_seconds(1, 3150.0, [], 0.5)


if __name__ == "__main__":
    unittest.main()
