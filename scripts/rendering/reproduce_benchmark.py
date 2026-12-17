from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.render_fingerprints import compare_perceptual_hash_maps, perceptual_hash_png


def compare_hash_maps(expected: dict[str, str], actual: dict[str, str]) -> dict:
    expected_keys = set(expected)
    actual_keys = set(actual)
    missing = sorted(expected_keys - actual_keys, key=int)
    unexpected = sorted(actual_keys - expected_keys, key=int)
    mismatched = sorted(
        (key for key in expected_keys & actual_keys if expected[key] != actual[key]),
        key=int,
    )
    return {
        "passed": not missing and not unexpected and not mismatched,
        "expected_frame_count": len(expected),
        "actual_frame_count": len(actual),
        "missing_frames": missing,
        "unexpected_frames": unexpected,
        "mismatched_frames": mismatched,
    }


def _run(command: list[str]) -> str:
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def reproduce_benchmark(blender: str, reference_report: Path, output_root: Path) -> dict:
    reference = json.loads(Path(reference_report).read_text(encoding="utf-8"))
    cycles_preview = next(item for item in reference["preview_engine_results"] if item["engine"] == "CYCLES")
    if cycles_preview.get("status") != "available":
        raise ValueError("reference report has no successful Cycles preview sample")
    preview_expected = cycles_preview.get("frame_hashes", {})
    final_expected = reference["final_resolution_cpu_cycles_sample"].get("frame_hashes", {})
    preview_perceptual = cycles_preview.get("perceptual_hashes", {})
    final_perceptual = reference["final_resolution_cpu_cycles_sample"].get("perceptual_hashes", {})
    if not preview_expected or not final_expected or not preview_perceptual or not final_perceptual:
        raise ValueError("reference report lacks exact/perceptual frame hashes for clean reproduction")

    output_root = Path(output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="av0001-clean-reproduction-", dir=output_root) as temporary:
        work = Path(temporary)
        scene = work / "scene.blend"
        manifest = work / "scene-manifest.json"
        _run([
            blender, "-b", "--factory-startup", "--python-exit-code", "17",
            "--python", "scripts/rendering/author_av0001.py", "--",
            "--output", str(scene), "--manifest", str(manifest),
            "--profile", "preview", "--engine", "CYCLES", "--samples", "16",
        ])
        scene_manifest = json.loads(manifest.read_text(encoding="utf-8"))
        if scene_manifest["scene_spec_fingerprint_sha256"] != reference["scene_spec_fingerprint_sha256"]:
            raise ValueError("clean runner authored a different canonical AV-0001 scene specification")

        preview_dir = work / "preview"
        preview_timing = work / "preview-timing.json"
        preview_dir.mkdir()
        _run([
            blender, "-b", str(scene), "--python-exit-code", "17",
            "--python", "scripts/rendering/render_chunk.py", "--",
            "--scene", str(scene), "--output-dir", str(preview_dir),
            "--frames", ",".join(preview_expected.keys()),
            "--profile", "preview", "--engine", "CYCLES", "--samples", "16",
            "--timing-report", str(preview_timing),
        ])
        preview_report = json.loads(preview_timing.read_text(encoding="utf-8"))
        preview_actual = {str(item["frame"]): item["sha256"] for item in preview_report["frames"]}
        preview_actual_perceptual = {
            str(frame): perceptual_hash_png(preview_dir / f"frame_{int(frame):04d}.png")
            for frame in preview_expected
        }

        final_dir = work / "final"
        final_timing = work / "final-timing.json"
        final_dir.mkdir()
        _run([
            blender, "-b", str(scene), "--python-exit-code", "17",
            "--python", "scripts/rendering/render_chunk.py", "--",
            "--scene", str(scene), "--output-dir", str(final_dir),
            "--frames", ",".join(final_expected.keys()),
            "--profile", "final", "--engine", "CYCLES", "--samples", "16",
            "--timing-report", str(final_timing),
        ])
        final_report = json.loads(final_timing.read_text(encoding="utf-8"))
        final_actual = {str(item["frame"]): item["sha256"] for item in final_report["frames"]}
        final_actual_perceptual = {
            str(frame): perceptual_hash_png(final_dir / f"frame_{int(frame):04d}.png")
            for frame in final_expected
        }

        preview_exact = compare_hash_maps(preview_expected, preview_actual)
        final_exact = compare_hash_maps(final_expected, final_actual)
        preview_comparison = compare_perceptual_hash_maps(preview_perceptual, preview_actual_perceptual)
        final_comparison = compare_perceptual_hash_maps(final_perceptual, final_actual_perceptual)
        report = {
            "schema_version": "1.0.0",
            "status": "clean_runner_reproduction_passed" if preview_comparison["passed"] and final_comparison["passed"] else "clean_runner_reproduction_failed",
            "film_id": "AV-0001",
            "scene_spec_fingerprint_sha256": scene_manifest["scene_spec_fingerprint_sha256"],
            "blender_version": scene_manifest["blender_version"],
            "preview_comparison": preview_comparison,
            "final_comparison": final_comparison,
            "exact_hashes_identical": preview_exact["passed"] and final_exact["passed"],
            "comparison_method": "64-bit DCT perceptual hash; exact PNG hashes are retained as provenance but may vary across different runner hosts",
            "runner": {"os": platform.platform(), "architecture": platform.machine(), "cpu_count": os.cpu_count()},
            "creative_files_uploaded": False,
        }
        (output_root / "reproduction-report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if report["status"] != "clean_runner_reproduction_passed":
            raise RuntimeError("AV-0001 clean-runner perceptual fingerprints differed from the benchmark runner")
        return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Re-render AV-0001 sample frames on a fresh public runner and compare perceptual fingerprints.")
    parser.add_argument("--blender", required=True)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()
    report = reproduce_benchmark(args.blender, args.reference, args.output_root)
    print(json.dumps({
        "status": report["status"],
        "preview_frames_matched": report["preview_comparison"]["actual_frame_count"],
        "final_frames_matched": report["final_comparison"]["actual_frame_count"],
        "creative_files_uploaded": report["creative_files_uploaded"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
