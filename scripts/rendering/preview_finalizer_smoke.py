from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.finalize import finalize_production
from scripts.rendering.render_fingerprints import build_scene_fingerprint, build_settings_fingerprint
from scripts.rendering.render_job_contract import load_job, validate_job
from scripts.rendering.secure_output import archive_frames, decrypt_file, encrypt_file


def _run(command: list[str]) -> str:
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_preview_finalizer_smoke(
    blender: str,
    ffmpeg: str,
    ffprobe: str,
    benchmark_report: Path,
    output_root: Path,
) -> dict:
    benchmark = json.loads(Path(benchmark_report).read_text(encoding="utf-8"))
    cycles = next(item for item in benchmark["preview_engine_results"] if item["engine"] == "CYCLES")
    if cycles["status"] != "available":
        raise ValueError("Cycles CPU preview benchmark is unavailable")
    estimate = float(cycles["estimated_full_preview_seconds"])
    frame_sizes = cycles["frame_sizes_bytes"]
    estimated_artifact_bytes = int(max(int(value) for value in frame_sizes.values()) * 144)
    if estimate <= 0 or estimated_artifact_bytes > 460 * 1024 * 1024:
        raise ValueError("preview benchmark exceeds the bounded free artifact budget")

    output_root = Path(output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="av0001-preview-finalizer-") as temporary:
        work = Path(temporary)
        identity = work / "test-age-identity.txt"
        _run(["age-keygen", "-o", str(identity)])
        identity.chmod(0o600)
        recipient = _run(["age-keygen", "-y", str(identity)]).strip().splitlines()[-1]

        scene = work / "scene.blend"
        manifest_path = work / "scene-manifest.json"
        _run([
            blender, "-b", "--factory-startup", "--python-exit-code", "17",
            "--python", "scripts/rendering/author_av0001.py", "--",
            "--output", str(scene), "--manifest", str(manifest_path),
            "--profile", "preview", "--engine", "CYCLES", "--samples", "16",
        ])
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["scene_spec_fingerprint_sha256"] != benchmark["scene_spec_fingerprint_sha256"]:
            raise ValueError("preview finalizer authored a different canonical AV-0001 scene")

        frames = work / "frames"
        frames.mkdir()
        timing_path = work / "worker-timing.json"
        frame_list = ",".join(str(frame) for frame in range(1, 145))
        _run([
            blender, "-b", str(scene), "--python-exit-code", "17",
            "--python", "scripts/rendering/render_chunk.py", "--",
            "--scene", str(scene), "--output-dir", str(frames),
            "--frames", frame_list, "--profile", "preview",
            "--engine", "CYCLES", "--samples", "16",
            "--timing-report", str(timing_path),
        ])
        timing = json.loads(timing_path.read_text(encoding="utf-8"))

        # Deliberately corrupt three PNGs after rendering. The finalizer must
        # detect the invalid bytes from disk and regenerate only these frames.
        injected_invalid = [5, 72, 144]
        for frame in injected_invalid:
            (frames / f"frame_{frame:04d}.png").write_bytes(b"deliberately-corrupted-png")

        scene_fp = build_scene_fingerprint(manifest)
        settings_fp = build_settings_fingerprint("preview", "CYCLES", 16, manifest["blender_version"])
        job_fp = validate_job(load_job())["job_fingerprint"]
        frame_hashes = {
            str(frame): _sha256(frames / f"frame_{frame:04d}.png")
            for frame in range(1, 145)
        }
        receipt = {
            "worker_id": "worker-01",
            "frames": list(range(1, 145)),
            "frame_sha256": frame_hashes,
            "frame_count": 144,
            "engine": "CYCLES",
            "profile": "preview",
            "samples": 16,
            "denoising": False,
            "job_fingerprint": job_fp,
            "scene_fingerprint_sha256": scene_fp,
            "settings_fingerprint_sha256": settings_fp,
            "mean_frame_seconds": timing["mean_frame_seconds"],
            "max_frame_seconds": timing["max_frame_seconds"],
        }

        upload = work / "encrypted-inputs"
        upload.mkdir()
        scene_encrypted = upload / "scene.blend.age"
        manifest_encrypted = upload / "scene-manifest.json.age"
        encrypt_file(scene, scene_encrypted, recipient)
        encrypt_file(manifest_path, manifest_encrypted, recipient)

        chunks = work / "chunks"
        chunks.mkdir()
        archive = work / "chunk.tar.gz"
        archive_frames([frames / f"frame_{frame:04d}.png" for frame in range(1, 145)], archive)
        encrypt_file(archive, chunks / "chunk-worker-01.tar.age", recipient)
        (chunks / "receipt-worker-01.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        render_plan = work / "render-plan.json"
        render_plan.write_text(json.dumps({
            "schema_version": "1.0.0",
            "profile": "preview",
            "scene_spec_fingerprint_sha256": manifest["scene_spec_fingerprint_sha256"],
            "benchmark_status": benchmark["status"],
            "selected_engine": "CYCLES",
            "selected_samples": 16,
            "denoising": False,
            "adaptive_estimate_seconds": estimate,
            "estimated_artifact_bytes": estimated_artifact_bytes,
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        final_upload = work / "final-upload"
        final_upload.mkdir()
        report = finalize_production(
            scene_encrypted=scene_encrypted,
            scene_manifest_encrypted=manifest_encrypted,
            chunks_dir=chunks,
            render_plan_path=render_plan,
            identity_file=identity,
            output_dir=final_upload,
            profile="preview",
            engine="CYCLES",
            samples=16,
            blender_bin=blender,
            ffmpeg_bin=ffmpeg,
            ffprobe_bin=ffprobe,
            max_recovery_frames=144,
            max_recovery_seconds=18000,
        )
        if report["recovery"]["frames_rerendered"] != injected_invalid:
            raise ValueError("finalizer did not selectively regenerate exactly the corrupted frames")
        if report["frame_count"] != 144 or report["status"] != "validated_and_encrypted":
            raise ValueError("preview finalizer failed its complete 144-frame acceptance")
        if report["plaintext_creative_uploads"] != 0:
            raise ValueError("preview finalizer reported plaintext creative uploads")

        # Verify the encrypted delivery can be recovered byte-for-byte with
        # the ephemeral test identity; keep the decrypted copy inside temp.
        restored_video = work / "restored-final.mp4"
        decrypt_file(final_upload / "preview.mp4.age", restored_video, identity)
        if _sha256(restored_video) != report["video"]["video_sha256"]:
            raise ValueError("encrypted final MP4 failed its authenticated round-trip hash check")

        result = {
            "schema_version": "1.0.0",
            "status": "av0001_preview_finalizer_smoke_passed",
            "profile": "preview",
            "engine": "CYCLES",
            "samples": 16,
            "frame_count": 144,
            "injected_corruption_frames": injected_invalid,
            "selective_recovery_frames": report["recovery"]["frames_rerendered"],
            "full_video_decode": report["video"]["full_decode"],
            "video_codec": report["video"]["codec"],
            "video_duration_seconds": report["video"]["duration_seconds"],
            "encrypted_output_size_bytes": report["encrypted_output"]["size_bytes"],
            "encrypted_output_round_trip": "passed",
            "plaintext_creative_uploads": 0,
            "ephemeral_test_identity": True,
            "runner": {"os": platform.platform(), "architecture": platform.machine(), "cpu_count": os.cpu_count()},
        }
        (output_root / "preview-finalizer-report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return result


def main() -> int:
    parser = argparse.ArgumentParser(description="End-to-end AV-0001 preview finalizer smoke with ephemeral encryption and injected PNG corruption.")
    parser.add_argument("--blender", required=True)
    parser.add_argument("--ffmpeg", required=True)
    parser.add_argument("--ffprobe", required=True)
    parser.add_argument("--benchmark-report", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()
    report = run_preview_finalizer_smoke(args.blender, args.ffmpeg, args.ffprobe, args.benchmark_report, args.output_root)
    print(json.dumps({
        "status": report["status"],
        "frames": report["frame_count"],
        "recovered_frames": report["selective_recovery_frames"],
        "full_decode": report["full_video_decode"],
        "plaintext_creative_uploads": report["plaintext_creative_uploads"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
