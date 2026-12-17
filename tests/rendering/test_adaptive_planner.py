from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.adaptive_planner import build_plan


class AdaptivePlannerTests(unittest.TestCase):
    def test_every_frame_is_assigned_exactly_once(self):
        plan = build_plan(list(range(1, 145)), {frame: 2.0 for frame in range(1, 145)})
        assigned = [frame for chunk in plan["chunks"] for frame in chunk["frames"]]
        self.assertEqual(sorted(assigned), list(range(1, 145)))
        self.assertEqual(len(assigned), len(set(assigned)))

    def test_plan_is_deterministic(self):
        timings = {frame: float((frame % 7) + 1) for frame in range(1, 145)}
        self.assertEqual(build_plan(list(range(1, 145)), timings), build_plan(list(range(1, 145)), timings))

    def test_matrix_is_bounded_by_project_and_github_limits(self):
        plan = build_plan(list(range(1, 145)), {frame: 90.0 for frame in range(1, 145)}, max_runners=50)
        self.assertLessEqual(plan["worker_count"], 8)
        self.assertLessEqual(plan["worker_count"], 20)
        self.assertLessEqual(plan["max_parallel"], 8)

    def test_skewed_frames_are_balanced_by_measured_cost(self):
        timings = {frame: 1.0 for frame in range(1, 145)}
        timings[1] = 1000.0
        timings[2] = 900.0
        plan = build_plan(list(range(1, 145)), timings, max_runners=4, target_job_seconds=1800)
        estimates = [chunk["estimated_seconds"] for chunk in plan["chunks"]]
        self.assertLessEqual(max(estimates) - min(estimates), 1000.0)

    def test_missing_timings_use_stable_even_distribution(self):
        plan = build_plan(list(range(1, 145)), {}, max_runners=4)
        counts = [len(chunk["frames"]) for chunk in plan["chunks"]]
        self.assertEqual(plan["worker_count"], 4)
        self.assertEqual([chunk["worker_id"] for chunk in plan["chunks"]], ["worker-01", "worker-02", "worker-03", "worker-04"])
        self.assertLessEqual(max(counts) - min(counts), 1)

    def test_empty_frames_and_invalid_timings_are_rejected(self):
        with self.assertRaises(ValueError):
            build_plan([], {})
        with self.assertRaises(ValueError):
            build_plan([1, 2], {1: -1.0, 2: 1.0})
        with self.assertRaises(ValueError):
            build_plan([1, 1], {1: 1.0})
        with self.assertRaisesRegex(ValueError, "planned frames"):
            build_plan([1, 2], {1: 1.0, 99: 2.0})
        with self.assertRaises(ValueError):
            build_plan([1, 2], {1: True, 2: 1.0})

    def test_artifact_budget_increases_worker_count_when_timing_does_not(self):
        frames = list(range(1, 145))
        plan = build_plan(
            frames,
            {frame: 1.0 for frame in frames},
            max_runners=8,
            target_job_seconds=2400,
            frame_size_samples={1: 10, 72: 10, 144: 10},
            max_chunk_bytes=500,
        )
        self.assertEqual(plan["worker_count"], 3)
        self.assertLessEqual(plan["estimated_max_chunk_bytes"], 500)
        assigned = [frame for chunk in plan["chunks"] for frame in chunk["frames"]]
        self.assertEqual(sorted(assigned), frames)

    def test_joint_time_and_artifact_balancing_avoids_a_false_budget_failure(self):
        timings = {1: 100.0, 2: 90.0, 3: 80.0, 4: 1.0}
        sizes = {1: 500, 2: 10, 3: 10, 4: 500}
        plan = build_plan(
            [1, 2, 3, 4], timings,
            max_runners=2, target_job_seconds=1000,
            frame_size_samples=sizes, max_chunk_bytes=600,
        )
        self.assertEqual(plan["worker_count"], 2)
        self.assertLessEqual(plan["estimated_max_chunk_bytes"], 600)

    def test_artifact_budget_rejects_missing_or_invalid_size_evidence(self):
        with self.assertRaises(ValueError):
            build_plan([1, 2], {1: 1.0, 2: 1.0}, max_chunk_bytes=100)
        with self.assertRaises(ValueError):
            build_plan([1, 2], {1: 1.0, 2: 1.0}, frame_size_samples={1: 0}, max_chunk_bytes=100)
        with self.assertRaises(ValueError):
            build_plan([1, 2], {1: 1.0, 2: 1.0}, frame_size_samples={1: 100, 2: 100}, max_chunk_bytes=50, max_runners=1)

    def test_worker_timeout_is_below_github_six_hour_limit(self):
        plan = build_plan(list(range(1, 145)), {frame: 1.0 for frame in range(1, 145)})
        self.assertLess(plan["job_timeout_seconds"], 21600)
        self.assertLessEqual(plan["job_timeout_seconds"], 19800)


if __name__ == "__main__":
    unittest.main()
