from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.failure_recovery import build_resume_plan


class FailureRecoveryTests(unittest.TestCase):
    def test_interrupted_worker_resumes_only_unfinished_frames(self):
        result = build_resume_plan(
            expected_frames=list(range(1, 13)),
            verified_frames=[1, 2, 3, 7, 8],
            failed_worker_frames=[4, 5, 6, 9, 10, 11, 12],
            retry_counts={},
            max_retries=2,
        )
        self.assertEqual(result["retain_frames"], [1, 2, 3, 7, 8])
        self.assertEqual(result["retry_frames"], [4, 5, 6, 9, 10, 11, 12])

    def test_retry_limit_stops_repeatedly_failing_frames(self):
        result = build_resume_plan(
            expected_frames=[1, 2, 3],
            verified_frames=[1],
            failed_worker_frames=[2, 3],
            retry_counts={2: 2, 3: 1},
            max_retries=2,
        )
        self.assertEqual(result["retry_frames"], [3])
        self.assertEqual(result["terminal_failures"], [2])

    def test_duplicate_or_out_of_range_receipts_are_rejected(self):
        with self.assertRaises(ValueError):
            build_resume_plan([1, 2], [1, 1], [], {}, 2)
        with self.assertRaises(ValueError):
            build_resume_plan([1, 2], [1], [3], {}, 2)

    def test_all_verified_frames_produce_no_work(self):
        result = build_resume_plan([1, 2, 3], [1, 2, 3], [], {}, 2)
        self.assertEqual(result["retry_frames"], [])
        self.assertEqual(result["terminal_failures"], [])

    def test_rejects_boolean_frames_and_non_integer_retry_limits(self):
        with self.assertRaises(ValueError):
            build_resume_plan([1, 2], [True], [], {})
        with self.assertRaises(ValueError):
            build_resume_plan([1, 2], [], [], {}, max_retries=1.5)
        with self.assertRaises(ValueError):
            build_resume_plan([1, 2], [], [], {99: 0})

    def test_rejects_boolean_retry_counts(self):
        with self.assertRaises(ValueError):
            build_resume_plan([1, 2], [], [1], {2: True})


if __name__ == "__main__":
    unittest.main()
