from __future__ import annotations
import sys

import argparse
import json
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.assemble_video import assemble_video
from scripts.rendering.failure_recovery import build_resume_plan
from scripts.rendering.frame_inventory import plan_recovery, scan_inventory
from scripts.rendering.synthetic_fixture import render_synthetic_frames


def run_integration(chunks_dir: Path, output_dir: Path, ffmpeg: str, ffprobe: str) -> dict:
    chunks_dir = Path(chunks_dir).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="animolume-synthetic-integration-") as temporary:
        work = Path(temporary)
        frames = work / "frames"
        frames.mkdir()
        for source in sorted(chunks_dir.glob("frame_*.png")):
            if source.is_symlink() or not source.is_file():
                raise ValueError("synthetic artifact contains an unsafe frame")
            destination = frames / source.name
            if destination.exists():
                raise ValueError("synthetic artifact chunks contain duplicate frames")
            shutil.copyfile(source, destination)

        fingerprints = {
            "job_fingerprint": "a" * 64,
            "scene_fingerprint": "b" * 64,
            "settings_fingerprint": "c" * 64,
            "profile": "preview",
            "expected_size": (640, 360),
        }
        expected = list(range(1, 145))
        inventory = scan_inventory(frames, expected, **fingerprints)
        recovery = plan_recovery(inventory, expected, **fingerprints, output_dir=frames)
        resume = build_resume_plan(expected, recovery["retain_frames"], recovery["render_frames"], {}, max_retries=1)
        render_synthetic_frames(resume["retry_frames"], frames)
        final_inventory = scan_inventory(frames, expected, **fingerprints)
        if final_inventory["missing_frames"] or final_inventory["invalid_frames"] or len(final_inventory["frames"]) != 144:
            raise ValueError("synthetic matrix recovery did not produce all 144 valid frames")

        reproduction = work / "clean-runner-reproduction"
        render_synthetic_frames(expected, reproduction)
        reproduced = scan_inventory(reproduction, expected, **fingerprints)
        original_hashes = {item["frame"]: item["sha256"] for item in final_inventory["frames"]}
        reproduction_hashes = {item["frame"]: item["sha256"] for item in reproduced["frames"]}
        if original_hashes != reproduction_hashes:
            raise ValueError("clean-runner synthetic reproduction changed frame hashes")

        video = work / "synthetic-integration.mp4"
        video_receipt = assemble_video(frames, video, "preview", ffmpeg_bin=ffmpeg, ffprobe_bin=ffprobe)
        report = {
            "schema_version": "1.0.0",
            "status": "synthetic_distributed_integration_passed",
            "fixture_only": True,
            "frame_count": 144,
            "recovered_frames": resume["retry_frames"],
            "clean_runner_reproduction": "passed",
            "identical_frame_hashes": True,
            "video": video_receipt,
            "plaintext_creative_assets": 0,
        }
        (output_dir / "integration-report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Recover, reproduce and encode the synthetic distributed-render fixture.")
    parser.add_argument("--chunks-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--ffmpeg", required=True)
    parser.add_argument("--ffprobe", required=True)
    args = parser.parse_args()
    report = run_integration(args.chunks_dir, args.output_dir, args.ffmpeg, args.ffprobe)
    print(json.dumps({
        "status": report["status"],
        "frame_count": report["frame_count"],
        "recovered_frame_count": len(report["recovered_frames"]),
        "clean_runner_reproduction": report["clean_runner_reproduction"],
        "video_full_decode": report["video"]["full_decode"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
