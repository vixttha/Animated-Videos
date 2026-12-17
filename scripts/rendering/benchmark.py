from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.adaptive_planner import build_plan
from scripts.rendering.render_fingerprints import perceptual_hash_png


def _run(command: list[str]) -> str:
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def _memory_total_mib() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) // 1024
    except OSError:
        return None
    return None


def parse_frame_list(value: str) -> list[int]:
    frames = [int(part.strip()) for part in value.split(",") if part.strip()]
    if not frames or len(frames) != len(set(frames)) or any(frame < 1 or frame > 144 for frame in frames):
        raise ValueError("benchmark frame list must contain unique frames from 1 through 144")
    return frames


def run_benchmark(blender: str, output_root: Path, *, preview_frames: str = "1,36,72,84,96,144", final_frames: str = "72,84,96") -> dict:
    preview_frame_numbers = parse_frame_list(preview_frames)
    final_frame_numbers = parse_frame_list(final_frames)
    output_root = Path(output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    report_path = output_root / "benchmark-report.json"
    work = Path(tempfile.mkdtemp(prefix="av0001-benchmark-", dir=output_root))
    scene = work / "av0001.blend"
    scene_manifest = work / "scene-manifest.json"
    records = []
    started = time.monotonic()
    try:
        _run([
            blender, "-b", "--factory-startup", "--python-exit-code", "17",
            "--python", "scripts/rendering/author_av0001.py", "--",
            "--output", str(scene), "--manifest", str(scene_manifest),
            "--profile", "preview", "--engine", "CYCLES", "--samples", "16",
        ])
        scene_data = json.loads(scene_manifest.read_text(encoding="utf-8"))
        for engine in ("BLENDER_EEVEE_NEXT", "CYCLES"):
            engine_dir = work / engine.lower()
            engine_dir.mkdir()
            timing = engine_dir / "timing.json"
            engine_started = time.monotonic()
            try:
                output = _run([
                    blender, "-b", str(scene), "--python-exit-code", "17",
                    "--python", "scripts/rendering/render_chunk.py", "--",
                    "--scene", str(scene), "--output-dir", str(engine_dir),
                    "--frames", preview_frames, "--profile", "preview",
                    "--engine", engine, "--samples", "16", "--timing-report", str(timing),
                ])
                measured = json.loads(timing.read_text(encoding="utf-8"))
                frame_seconds = {item["frame"]: item["seconds"] for item in measured["frames"]}
                preview_sizes = {int(item["frame"]): int(item["size_bytes"]) for item in measured["frames"]}
                max_preview_frame_bytes = max(preview_sizes.values())
                conservative_preview_sizes = {frame: max_preview_frame_bytes for frame in range(1, 145)}
                plan = build_plan(
                    list(range(1, 145)), frame_seconds,
                    max_runners=8, github_concurrency_limit=20,
                    target_job_seconds=2400, job_timeout_seconds=19800,
                    frame_size_samples=conservative_preview_sizes,
                    max_chunk_bytes=240 * 1024 * 1024,
                )
                estimated_preview_artifact_bytes = max_preview_frame_bytes * 144
                preview_storage_budget_passed = estimated_preview_artifact_bytes <= 460 * 1024 * 1024
                records.append({
                    "engine": engine, "status": "available",
                    "preview_frames_tested": measured["frame_count"],
                    "mean_frame_seconds": measured["mean_frame_seconds"],
                    "max_frame_seconds": measured["max_frame_seconds"],
                    "frame_timings": frame_seconds,
                    "frame_hashes": {str(item["frame"]): item["sha256"] for item in measured["frames"]},
                    "frame_sizes_bytes": {str(item["frame"]): item["size_bytes"] for item in measured["frames"]},
                    "perceptual_hashes": {str(frame): perceptual_hash_png(engine_dir / f"frame_{frame:04d}.png") for frame in preview_frame_numbers},
                    "estimated_full_preview_seconds": round(statistics.mean(frame_seconds.values()) * 144, 3),
                    "estimated_artifact_bytes": estimated_preview_artifact_bytes,
                    "storage_budget_passed": preview_storage_budget_passed,
                    "adaptive_preview_plan": plan,
                    "engine_wall_seconds": round(time.monotonic() - engine_started, 3),
                })
            except subprocess.CalledProcessError as exc:
                records.append({
                    "engine": engine, "status": "unavailable",
                    "reason": "headless_runner_engine_error",
                    "exit_code": exc.returncode,
                    "engine_wall_seconds": round(time.monotonic() - engine_started, 3),
                })

        final_dir = work / "final-cycles"
        final_dir.mkdir()
        final_timing = final_dir / "timing.json"
        final_started = time.monotonic()
        final_output = _run([
            blender, "-b", str(scene), "--python-exit-code", "17",
            "--python", "scripts/rendering/render_chunk.py", "--",
            "--scene", str(scene), "--output-dir", str(final_dir),
            "--frames", final_frames, "--profile", "final",
            "--engine", "CYCLES", "--samples", "16", "--denoising", "--timing-report", str(final_timing),
        ])
        final_measured = json.loads(final_timing.read_text(encoding="utf-8"))
        final_seconds = {item["frame"]: item["seconds"] for item in final_measured["frames"]}
        final_sizes = {int(item["frame"]): int(item["size_bytes"]) for item in final_measured["frames"]}
        max_final_frame_bytes = max(final_sizes.values())
        conservative_frame_sizes = {frame: max_final_frame_bytes for frame in range(1, 145)}
        final_plan = build_plan(
            list(range(1, 145)), final_seconds,
            max_runners=8, github_concurrency_limit=20,
            target_job_seconds=2400, job_timeout_seconds=19800,
            frame_size_samples=conservative_frame_sizes,
            max_chunk_bytes=240 * 1024 * 1024,
        )
        estimated_artifact_bytes = max_final_frame_bytes * 144
        storage_budget_bytes = 460 * 1024 * 1024
        storage_budget_passed = estimated_artifact_bytes <= storage_budget_bytes
        report = {
            "schema_version": "1.0.0",
            "status": "benchmark_completed",
            "film_id": "AV-0001",
            "runner": {
                "os": platform.platform(),
                "architecture": platform.machine(),
                "cpu_count": os.cpu_count(),
                "memory_total_mib": _memory_total_mib(),
                "image_os": os.environ.get("ImageOS"),
                "image_version": os.environ.get("ImageVersion"),
            },
            "blender": {"version": scene_data["blender_version"], "archive_sha256": "6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204"},
            "scene_spec_fingerprint_sha256": scene_data["scene_spec_fingerprint_sha256"],
            "preview_engine_results": records,
            "final_resolution_cpu_cycles_sample": {
                "resolution": [1920, 1080], "samples": 16,
                "denoising": final_measured["denoising"],
                "frames_tested": final_measured["frame_count"],
                "mean_frame_seconds": final_measured["mean_frame_seconds"],
                "max_frame_seconds": final_measured["max_frame_seconds"],
                "frame_timings": final_seconds,
                "frame_hashes": {str(item["frame"]): item["sha256"] for item in final_measured["frames"]},
                "frame_sizes_bytes": {str(item["frame"]): item["size_bytes"] for item in final_measured["frames"]},
                "perceptual_hashes": {str(frame): perceptual_hash_png(final_dir / f"frame_{frame:04d}.png") for frame in final_frame_numbers},
                "estimated_full_final_seconds": round(statistics.mean(final_seconds.values()) * 144, 3),
                "estimated_artifact_bytes": estimated_artifact_bytes,
                "storage_budget_bytes": storage_budget_bytes,
                "storage_budget_passed": storage_budget_passed,
                "adaptive_plan": final_plan,
                "wall_seconds": round(time.monotonic() - final_started, 3),
            },
            "elapsed_seconds": round(time.monotonic() - started, 3),
            "creative_files_uploaded": False,
            "note": "Benchmark frames and native scene are ephemeral; only this sanitized report is eligible for artifact upload.",
        }
        report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return report
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark AV-0001 on the current free public runner.")
    parser.add_argument("--blender", required=True)
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--preview-frames", default="1,36,72,84,96,144")
    parser.add_argument("--final-frames", default="72,84,96")
    args = parser.parse_args()
    report = run_benchmark(args.blender, args.output_root, preview_frames=args.preview_frames, final_frames=args.final_frames)
    final = report["final_resolution_cpu_cycles_sample"]
    print(json.dumps({
        "status": report["status"],
        "elapsed_seconds": report["elapsed_seconds"],
        "preview_engines": [{"engine": x["engine"], "status": x["status"]} for x in report["preview_engine_results"]],
        "final_estimate_seconds": final["estimated_full_final_seconds"],
        "final_denoising": final["denoising"],
        "estimated_artifact_bytes": final["estimated_artifact_bytes"],
        "storage_budget_passed": final["storage_budget_passed"],
        "adaptive_worker_count": final["adaptive_plan"]["worker_count"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
