from __future__ import annotations
import sys

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.adaptive_planner import build_plan
from scripts.rendering.assemble_video import assemble_video
from scripts.rendering.failure_recovery import build_resume_plan
from scripts.rendering.frame_inventory import plan_recovery, scan_inventory
from scripts.rendering.render_job_contract import DEFAULT_JOB, fingerprint, load_job, validate_job
from scripts.rendering.render_fingerprints import build_scene_fingerprint, build_settings_fingerprint
from scripts.rendering.secure_output import (
    SecureOutputError, assert_ciphertext_only, decrypt_file, encrypt_file,
    safe_extract_frame_archive, validate_identity,
)


def _read_json(path: Path) -> dict:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if type(value) is not dict:
        raise ValueError("expected a JSON object")
    return value


def _load_worker_receipts(chunks_dir: Path) -> dict[str, dict]:
    root = Path(chunks_dir)
    receipts = {}
    assigned_frames: set[int] = set()
    archive_names = set()
    for entry in root.iterdir():
        if entry.is_symlink() or not entry.is_file():
            raise ValueError("chunk directory may contain only regular receipt and archive files")
        if re.fullmatch(r"receipt-worker-[0-9]{2}\.json", entry.name):
            continue
        if re.fullmatch(r"chunk-worker-[0-9]{2}\.tar\.age", entry.name):
            archive_names.add(entry.name)
            continue
        raise ValueError(f"unexpected file in encrypted chunk directory: {entry.name}")
    for path in sorted(root.glob("receipt-*.json")):
        if path.is_symlink() or not path.is_file():
            raise ValueError("worker receipt must be a regular file")
        value = _read_json(path)
        worker_id = value.get("worker_id")
        frames = value.get("frames")
        if not isinstance(worker_id, str) or re.fullmatch(r"worker-[0-9]{2}", worker_id) is None or path.name != f"receipt-{worker_id}.json" or type(frames) is not list:
            raise ValueError("worker receipt identity, filename or frame list is invalid")
        receipt_engine = value.get("engine")
        receipt_denoising = value.get("denoising")
        if receipt_engine == "CYCLES" and type(receipt_denoising) is not bool:
            raise ValueError("Cycles worker receipt must declare its denoising setting")
        if receipt_engine != "CYCLES" and receipt_denoising is not None:
            raise ValueError("non-Cycles worker receipt must not declare Cycles denoising")
        if any(type(frame) is not int or not 1 <= frame <= 144 for frame in frames):
            raise ValueError("worker receipt contains an out-of-range or non-integer frame")
        if len(frames) != len(set(frames)):
            raise ValueError("worker receipt contains duplicate frames")
        if worker_id in receipts:
            raise ValueError("duplicate worker receipt")
        hashes = value.get("frame_sha256")
        if type(hashes) is not dict or set(hashes) != {str(frame) for frame in frames}:
            raise ValueError("worker receipt frame hash inventory is incomplete")
        if any(not isinstance(digest, str) or len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest) for digest in hashes.values()):
            raise ValueError("worker receipt contains an invalid frame hash")
        if type(value.get("frame_count")) is not int or value["frame_count"] != len(frames):
            raise ValueError("worker receipt frame count mismatch")
        overlap = assigned_frames.intersection(frames)
        if overlap:
            raise ValueError(f"worker receipts contain overlapping frame assignments: {sorted(overlap)}")
        for timing_key in ("mean_frame_seconds", "max_frame_seconds"):
            timing_value = value.get(timing_key)
            if type(timing_value) not in (int, float) or not math.isfinite(timing_value) or timing_value <= 0:
                raise ValueError(f"worker receipt {timing_key} must be finite positive seconds")
        assigned_frames.update(frames)
        receipts[worker_id] = value
    expected_archive_names = {f"chunk-{worker_id}.tar.age" for worker_id in receipts}
    if not archive_names.issubset(expected_archive_names):
        raise ValueError("encrypted chunk archive has no matching worker receipt")
    return receipts


def estimate_recovery_seconds(frame_count: int, benchmark_total_seconds: float, worker_max_frame_seconds: list[float], safety_factor: float = 1.5) -> float:
    if type(frame_count) is not int or frame_count < 0 or frame_count > 144:
        raise ValueError("recovery frame count is outside the authorized range")
    if not isinstance(benchmark_total_seconds, (int, float)) or not math.isfinite(benchmark_total_seconds) or benchmark_total_seconds <= 0:
        raise ValueError("a finite positive benchmark estimate is required for bounded recovery")
    if not isinstance(safety_factor, (int, float)) or not math.isfinite(safety_factor) or safety_factor < 1.0 or safety_factor > 3.0:
        raise ValueError("recovery safety factor must be between 1.0 and 3.0")
    if any(not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0 for value in worker_max_frame_seconds):
        raise ValueError("worker frame timings must be finite positive seconds")
    measured_max = max(worker_max_frame_seconds, default=0.0)
    estimated_per_frame = max(float(benchmark_total_seconds) / 144.0, float(measured_max))
    return round(frame_count * estimated_per_frame * safety_factor, 3)


def finalize_production(
    *,
    scene_encrypted: Path,
    scene_manifest_encrypted: Path,
    chunks_dir: Path,
    render_plan_path: Path,
    identity_file: Path,
    output_dir: Path,
    profile: str,
    engine: str,
    samples: int,
    blender_bin: str,
    ffmpeg_bin: str,
    ffprobe_bin: str,
    job_path: Path = DEFAULT_JOB,
    max_recovery_frames: int = 144,
    max_recovery_seconds: int = 18000,
) -> dict:
    if profile not in {"preview", "final"}:
        raise ValueError("profile must be preview or final")
    if os.environ.get("GITHUB_ACTIONS") == "true" and profile == "final":
        raise ValueError("full 1080p film production is blocked on GitHub-hosted Actions; use the final profile only for bounded software benchmarks")
    if engine not in {"CYCLES", "BLENDER_EEVEE_NEXT"}:
        raise ValueError("unsupported render engine")
    if type(samples) is not int or samples < 1 or samples > 256:
        raise ValueError("samples must be an integer between 1 and 256")
    if type(max_recovery_frames) is not int or max_recovery_frames < 0 or max_recovery_frames > 144:
        raise ValueError("invalid bounded recovery frame ceiling")
    if type(max_recovery_seconds) is not int or max_recovery_seconds < 1 or max_recovery_seconds > 19800:
        raise ValueError("recovery budget must remain within the 5.5-hour project limit")

    identity = Path(identity_file)
    recipient = validate_identity(identity)
    raw_output_dir = Path(output_dir)
    if raw_output_dir.is_symlink():
        raise ValueError("final upload directory must not be a symlink")
    raw_chunks_dir = Path(chunks_dir)
    raw_render_plan = Path(render_plan_path)
    if raw_chunks_dir.is_symlink():
        raise ValueError("encrypted chunk directory must not be a symlink")
    raw_chunks_dir.mkdir(parents=True, exist_ok=True)
    if not raw_chunks_dir.is_dir():
        raise ValueError("encrypted chunk directory must be a real directory")
    if raw_render_plan.is_symlink() or not raw_render_plan.is_file():
        raise ValueError("sanitized render plan must be a regular file")
    raw_scene_encrypted = Path(scene_encrypted)
    raw_manifest_encrypted = Path(scene_manifest_encrypted)
    if raw_scene_encrypted.is_symlink() or raw_manifest_encrypted.is_symlink():
        raise ValueError("encrypted scene inputs must not be symlinks")
    job_manifest = load_job(job_path)
    job = validate_job(job_manifest)
    output_dir = raw_output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    if any(output_dir.iterdir()):
        raise ValueError("final upload directory must be empty before production")

    with tempfile.TemporaryDirectory(prefix="animolume-finalize-") as temporary:
        work = Path(temporary)
        scene_path = work / "av0001.blend"
        manifest_path = work / "scene-manifest.json"
        frames_dir = work / "frames"
        frames_dir.mkdir()
        decrypt_file(scene_encrypted, scene_path, identity)
        decrypt_file(scene_manifest_encrypted, manifest_path, identity)
        scene_manifest = _read_json(manifest_path)
        render_plan = _read_json(raw_render_plan)
        if render_plan.get("profile") != profile or render_plan.get("selected_engine") != engine:
            raise ValueError("render plan profile/engine mismatch")
        if render_plan.get("benchmark_status") != "benchmark_completed":
            raise ValueError("render plan must be based on a completed real-runner benchmark")
        if render_plan.get("selected_samples") != samples:
            raise ValueError("render plan sample count mismatch")
        expected_denoising = (profile == "final") if engine == "CYCLES" else None
        if render_plan.get("denoising") is not expected_denoising:
            raise ValueError("render plan denoising setting mismatch")
        if render_plan.get("scene_spec_fingerprint_sha256") != scene_manifest.get("scene_spec_fingerprint_sha256"):
            raise ValueError("render plan scene fingerprint mismatch")
        estimated_artifact_bytes = render_plan.get("estimated_artifact_bytes")
        if type(estimated_artifact_bytes) is not int or estimated_artifact_bytes < 1 or estimated_artifact_bytes > 460 * 1024 * 1024:
            raise ValueError("render plan exceeds the 460 MiB artifact budget")
        benchmark_total_seconds = render_plan.get("adaptive_estimate_seconds")
        if scene_manifest.get("film_id") != "AV-0001":
            raise ValueError("encrypted scene manifest is not AV-0001")
        if scene_manifest.get("profile", {}).get("name") != profile:
            raise ValueError("scene manifest profile mismatch")
        if scene_manifest.get("scene_sha256") != _sha256(scene_path):
            raise ValueError("decrypted scene does not match its authenticated manifest")
        if scene_manifest.get("timeline", {}).get("frame_count") != 144:
            raise ValueError("scene manifest timeline mismatch")
        if scene_manifest.get("source_documents") != job_manifest["film"]["source_documents"]:
            raise ValueError("scene manifest canonical source pins mismatch")
        if scene_manifest.get("rig", {}).get("root_fixed") is not True or scene_manifest.get("rig", {}).get("feet_fixed") is not True:
            raise ValueError("scene manifest rig stability mismatch")
        if scene_manifest.get("animation", {}).get("lamp_light_ramp") != {"start_frame": 73, "end_frame": 96}:
            raise ValueError("scene manifest lamp timing mismatch")
        if scene_manifest.get("render", {}).get("engine") != engine:
            raise ValueError("scene render engine mismatch")
        render_settings = scene_manifest.get("render", {})
        if render_settings.get("png_compression") != 100:
            raise ValueError("scene PNG compression must use the verified lossless storage profile")
        if render_settings.get("cycles_seed") != 41 or render_settings.get("adaptive_sampling") is not False:
            raise ValueError("scene Cycles seed/adaptive sampling settings mismatch")
        if render_settings.get("denoising") is not expected_denoising or render_settings.get("threads_mode") != "AUTO":
            raise ValueError("scene denoising/thread settings mismatch")
        if render_settings.get("transparent") is not False or render_settings.get("color_management") != "Standard":
            raise ValueError("scene transparency/color-management settings mismatch")
        if render_settings.get("fps_base") != 1.0:
            raise ValueError("scene frame-rate base must be exactly 1.0")
        if engine == "CYCLES" and scene_manifest.get("render", {}).get("samples") != samples:
            raise ValueError("scene render sample count mismatch")
        expected_asset_ids = {
            "AV-0001-CHAR-001", "AV-0001-RIG-CHAR-001", "AV-0001-ENV-PLANT-001",
            "AV-0001-PROP-POT-001", "AV-0001-ENV-GREENHOUSE-001", "AV-0001-MAT-001",
            "AV-0001-LGT-001", "AV-0001-CAM-001", "AV-0001-ANIM-001",
        }
        if not expected_asset_ids.issubset(set(scene_manifest.get("asset_ids", []))):
            raise ValueError("scene manifest asset register is incomplete")
        scene_fingerprint = build_scene_fingerprint(scene_manifest)
        expected_size = (640, 360) if profile == "preview" else (1920, 1080)
        settings_fingerprint = build_settings_fingerprint(
            profile, engine, samples, scene_manifest.get("blender_version", ""),
            denoising=expected_denoising,
        )

        receipts = _load_worker_receipts(chunks_dir)
        assigned_frames = []
        for receipt in receipts.values():
            if receipt.get("engine") != engine or receipt.get("profile") != profile:
                raise ValueError("worker receipt render profile/engine mismatch")
            if receipt.get("samples") != (samples if engine == "CYCLES" else None):
                raise ValueError("worker receipt render sample count mismatch")
            if receipt.get("denoising") is not expected_denoising:
                raise ValueError("worker receipt denoising setting mismatch")
            if receipt.get("job_fingerprint") != job["job_fingerprint"]:
                raise ValueError("worker receipt job fingerprint mismatch")
            if receipt.get("scene_fingerprint_sha256") != scene_fingerprint:
                raise ValueError("worker receipt scene fingerprint mismatch")
            if receipt.get("settings_fingerprint_sha256") != settings_fingerprint:
                raise ValueError("worker receipt settings fingerprint mismatch")
            assigned_frames.extend(receipt["frames"])
        if len(assigned_frames) != len(set(assigned_frames)):
            raise ValueError("worker receipts assign a frame more than once")
        archive_receipts = []
        for worker_id, receipt in sorted(receipts.items()):
            archive = Path(chunks_dir) / f"chunk-{worker_id}.tar.age"
            if archive.is_symlink() or not archive.is_file() or archive.stat().st_size > 240 * 1024 * 1024:
                archive_receipts.append({"worker_id": worker_id, "frames": sorted(receipt["frames"]), "frame_count": 0, "archive_verified": False})
                continue
            tar_path = work / f"{worker_id}.tar.gz"
            extracted = []
            try:
                decrypt_file(archive, tar_path, identity)
                extracted = safe_extract_frame_archive(
                    tar_path, frames_dir, allowed_frames=set(receipt["frames"]),
                    max_total_bytes=240 * 1024 * 1024,
                )
                expected_hashes = receipt.get("frame_sha256", {})
                if {item["frame"] for item in extracted} != set(receipt["frames"]):
                    raise SecureOutputError("frame archive does not match worker frame assignment")
                if set(expected_hashes) != {str(frame) for frame in receipt["frames"]}:
                    raise SecureOutputError("worker receipt hash inventory is incomplete")
                for item in extracted:
                    if expected_hashes.get(str(item["frame"])) != item["sha256"]:
                        raise SecureOutputError("frame archive hash does not match worker receipt")
                archive_receipts.append({
                    "worker_id": worker_id,
                    "frames": sorted(receipt["frames"]),
                    "frame_count": len(extracted),
                    "archive_verified": True,
                })
            except (OSError, ValueError, subprocess.CalledProcessError, json.JSONDecodeError):
                for item in extracted:
                    (frames_dir / f"frame_{item['frame']:04d}.png").unlink(missing_ok=True)
                archive_receipts.append({
                    "worker_id": worker_id,
                    "frames": sorted(receipt["frames"]),
                    "frame_count": 0,
                    "archive_verified": False,
                })

        expected_frames = list(range(1, 145))
        fingerprints = {
            "job_fingerprint": job["job_fingerprint"],
            "scene_fingerprint": scene_fingerprint,
            "settings_fingerprint": settings_fingerprint,
            "profile": profile,
            "expected_size": expected_size,
        }
        inventory = scan_inventory(frames_dir, expected_frames, **fingerprints)
        recovery = plan_recovery(inventory, expected_frames, **fingerprints, output_dir=frames_dir)
        resume = build_resume_plan(
            expected_frames=expected_frames,
            verified_frames=recovery["retain_frames"],
            failed_worker_frames=recovery["render_frames"],
            retry_counts={},
            max_retries=1,
        )
        retry_frames = resume["retry_frames"]
        if len(retry_frames) > max_recovery_frames:
            raise ValueError(f"bounded local recovery would require {len(retry_frames)} frames; limit is {max_recovery_frames}")
        recovery_estimate = estimate_recovery_seconds(
            len(retry_frames),
            benchmark_total_seconds,
            [float(receipt.get("max_frame_seconds", 0.0)) for receipt in receipts.values()],
        )
        if recovery_estimate > max_recovery_seconds:
            raise ValueError(
                f"bounded local recovery estimate {recovery_estimate:.1f}s exceeds "
                f"the {max_recovery_seconds}s recovery budget; rerun failed matrix chunks."
            )
        recovery_timing = work / "recovery-timing.json"
        if retry_frames:
            command = [
                blender_bin, "-b", str(scene_path), "--python-exit-code", "17",
                "--python", "scripts/rendering/render_chunk.py", "--",
                "--scene", str(scene_path), "--output-dir", str(frames_dir),
                "--frames", ",".join(str(frame) for frame in retry_frames),
                "--profile", profile, "--engine", engine, "--samples", str(samples),
                "--denoising" if expected_denoising is True else "--no-denoising",
                "--replace-existing", "--timing-report", str(recovery_timing),
            ]
            subprocess.run(command, check=True, capture_output=True, text=True)

        final_inventory = scan_inventory(frames_dir, expected_frames, **fingerprints)
        total_frame_bytes = sum(item["size_bytes"] for item in final_inventory["frames"])
        if total_frame_bytes > 460 * 1024 * 1024:
            raise ValueError("verified PNG frames exceed the 460 MiB project artifact budget")
        if final_inventory["missing_frames"] or final_inventory["invalid_frames"] or len(final_inventory["frames"]) != 144:
            raise ValueError("final frame inventory is incomplete or invalid after bounded recovery")

        video_name = "preview.mp4" if profile == "preview" else "final.mp4"
        video_path = work / video_name
        video_receipt = assemble_video(
            frames_dir, video_path, profile,
            ffmpeg_bin=ffmpeg_bin, ffprobe_bin=ffprobe_bin,
        )
        encrypted_receipt = encrypt_file(video_path, output_dir / f"{video_name}.age", recipient)
        if encrypted_receipt["size_bytes"] > 20 * 1024 * 1024:
            raise ValueError("encrypted final video exceeds the 20 MiB artifact budget")
        report = {
            "schema_version": "1.0.0",
            "status": "validated_and_encrypted",
            "job_id": job["job_id"],
            "film_id": "AV-0001",
            "profile": profile,
            "engine": engine,
            "samples": samples if engine == "CYCLES" else None,
            "scene_fingerprint_sha256": scene_fingerprint,
            "settings_fingerprint_sha256": settings_fingerprint,
            "frame_count": 144,
            "frame_sha256": [{"frame": item["frame"], "sha256": item["sha256"]} for item in final_inventory["frames"]],
            "worker_receipts": archive_receipts,
            "recovery": {
                "frames_rerendered": retry_frames, "max_retries": 1,
                "max_local_recovery_frames": max_recovery_frames,
                "estimated_seconds": recovery_estimate,
                "budget_seconds": max_recovery_seconds,
                "safety_factor": 1.5,
            },
            "video": video_receipt,
            "encrypted_output": encrypted_receipt,
            "plaintext_creative_uploads": 0,
        }
        report_path = output_dir / "render-report.json"
        report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        assert_ciphertext_only(output_dir)
        return report


def _sha256(path: Path) -> str:
    import hashlib
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify, recover, assemble and encrypt AV-0001 output.")
    parser.add_argument("--scene-encrypted", type=Path, required=True)
    parser.add_argument("--scene-manifest-encrypted", type=Path, required=True)
    parser.add_argument("--chunks-dir", type=Path, required=True)
    parser.add_argument("--render-plan", type=Path, required=True)
    parser.add_argument("--identity", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--profile", choices=("preview", "final"), required=True)
    parser.add_argument("--engine", choices=("CYCLES", "BLENDER_EEVEE_NEXT"), required=True)
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--blender", required=True)
    parser.add_argument("--ffmpeg", required=True)
    parser.add_argument("--ffprobe", required=True)
    parser.add_argument("--job", type=Path, default=DEFAULT_JOB)
    parser.add_argument("--max-recovery-frames", type=int, default=144)
    parser.add_argument("--max-recovery-seconds", type=int, default=18000)
    args = parser.parse_args()
    report = finalize_production(
        scene_encrypted=args.scene_encrypted,
        scene_manifest_encrypted=args.scene_manifest_encrypted,
        chunks_dir=args.chunks_dir,
        render_plan_path=args.render_plan,
        identity_file=args.identity,
        output_dir=args.output_dir,
        profile=args.profile,
        engine=args.engine,
        samples=args.samples,
        blender_bin=args.blender,
        ffmpeg_bin=args.ffmpeg,
        ffprobe_bin=args.ffprobe,
        job_path=args.job,
        max_recovery_frames=args.max_recovery_frames,
        max_recovery_seconds=args.max_recovery_seconds,
    )
    print(json.dumps({
        "status": report["status"],
        "film_id": report["film_id"],
        "profile": report["profile"],
        "frame_count": report["frame_count"],
        "recovery_frames": report["recovery"]["frames_rerendered"],
        "plaintext_creative_uploads": report["plaintext_creative_uploads"],
        "encrypted_output_sha256": report["encrypted_output"]["sha256"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
