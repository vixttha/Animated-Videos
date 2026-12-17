from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering import finalize


class FinalizerCliContractTests(unittest.TestCase):
    def test_cli_exposes_required_render_plan_argument(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["finalize.py", "--help"]), contextlib.redirect_stdout(output):
            with self.assertRaises(SystemExit) as raised:
                finalize.main()
        self.assertEqual(raised.exception.code, 0)
        self.assertIn("--render-plan", output.getvalue())

    def test_worker_receipt_identity_is_restricted_and_matches_filename(self):
        import json
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            unsafe = root / "receipt-worker-01.json"
            unsafe.write_text(json.dumps({
                "worker_id": "worker-../../outside",
                "frames": [1],
                "frame_sha256": {"1": "a" * 64},
                "frame_count": 1,
            }))
            with self.assertRaisesRegex(ValueError, "identity"):
                finalize._load_worker_receipts(root)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            mismatch = root / "receipt-worker-01.json"
            mismatch.write_text(json.dumps({
                "worker_id": "worker-02",
                "frames": [1],
                "frame_sha256": {"1": "a" * 64},
                "frame_count": 1,
            }))
            with self.assertRaisesRegex(ValueError, "identity"):
                finalize._load_worker_receipts(root)

    def test_worker_receipts_reject_overlapping_frame_assignments(self):
        import json
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for worker in ("worker-01", "worker-02"):
                (root / f"receipt-{worker}.json").write_text(json.dumps({
                    "worker_id": worker,
                    "frames": [1],
                    "frame_sha256": {"1": "a" * 64},
                    "frame_count": 1,
                    "mean_frame_seconds": 1.0,
                    "max_frame_seconds": 1.0,
                }))
            with self.assertRaisesRegex(ValueError, "overlapping frame assignments"):
                finalize._load_worker_receipts(root)

    def test_empty_chunk_directory_is_a_valid_full_recovery_input(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(finalize._load_worker_receipts(root), {})

    def test_chunk_directory_rejects_unexpected_and_orphan_archive_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "untracked.txt").write_text("unexpected")
            with self.assertRaisesRegex(ValueError, "unexpected file"):
                finalize._load_worker_receipts(root)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "chunk-worker-01.tar.age").write_bytes(b"ciphertext")
            with self.assertRaisesRegex(ValueError, "no matching worker receipt"):
                finalize._load_worker_receipts(root)

    def test_recovery_estimate_rejects_non_finite_timings(self):
        with self.assertRaisesRegex(ValueError, "finite positive"):
            finalize.estimate_recovery_seconds(1, float("nan"), [])
        with self.assertRaisesRegex(ValueError, "finite positive"):
            finalize.estimate_recovery_seconds(1, 100.0, [float("nan")])

    def test_github_actions_cannot_finalize_a_full_1080p_film(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"GITHUB_ACTIONS": "true"}):
            with self.assertRaisesRegex(ValueError, "full 1080p film production is blocked"):
                finalize.finalize_production(
                    scene_encrypted=Path("missing-scene.age"),
                    scene_manifest_encrypted=Path("missing-manifest.age"),
                    chunks_dir=Path("missing-chunks"),
                    render_plan_path=Path("missing-plan.json"),
                    identity_file=Path("missing-identity.txt"),
                    output_dir=Path("missing-output"),
                    profile="final", engine="CYCLES", samples=16,
                    blender_bin="blender", ffmpeg_bin="ffmpeg", ffprobe_bin="ffprobe",
                )

    def test_finalizer_requires_a_real_benchmark_and_matching_samples(self):
        source = (ROOT / "scripts/rendering/finalize.py").read_text(encoding="utf-8")
        self.assertIn('render_plan.get("benchmark_status") != "benchmark_completed"', source)
        self.assertIn('render_plan.get("selected_samples") != samples', source)


if __name__ == "__main__":
    unittest.main()
