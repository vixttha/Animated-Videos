from __future__ import annotations
import sys

import argparse
import json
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
    receipts = {}
    for path in sorted(Path(chunks_dir).glob("receipt-*.json")):
        if path.is_symlink() or not path.is_file():
            raise ValueError("worker receipt must be a regular file")
        value = _read_json(path)
        worker_id = value.get("worker_id")
        frames = value.get("frames")
        if not isinstance(worker_id, str) or not worker_id.startswith("worker-") or type(frames) is not list:
            raise ValueError("worker receipt identity or frame list is invalid")
        if len(frames) != len(set(frames)) or any(type(frame) is not int or not 1 <= frame <= 144 for frame in frames):
            raise ValueError("worker receipt contains duplicate or out-of-range frames")
        if worker_id in receipts:
            raise ValueError("duplicate worker receipt")
        receipts[worker_id] = value
    return receipts


def finalize_production(
    *,
    scene_encrypted: Path,
    scene_manifest_encrypted: Path,
    chunks_dir: Path,
    identity_file: Path,
    output_dir: Path,
    profile: str,
    engine: str,
    samples: int,
    blender_bin: str,
    ffmpeg_bin: str,
    ffprobe_bin: str,
    job_path: Path = DEFAULT_JOB,
    max_recovery_frames: int = 36,
) -> dict:
    if profile not in {"preview", "final"}:
        raise ValueError("profile must be preview or final")
    if engine not in {"CYCLES", "BLENDER_EEVEE_NEXT"}:
        raise ValueError("unsupported render engine")
    if samples < 1 or samples > 256:
        raise ValueError("samples must be between 1 and 256")
    if max_recovery_frames < 0 or max_recovery_frames > 144:
        raise ValueError("invalid bounded recovery frame ceiling")

    identity = Path(identity_file)
    recipient = validate_identity(identity)
    job = validate_job(load_job(job_path))
    output_dir = Path(output_dir).resolve()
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
        if scene_manifest.get("film_id") != "AV-0001":
            raise ValueError("encrypted scene manifest is not AV-0001")
        if scene_manifest.get("profile", {}).get("name") != profile:
            raise ValueError("scene manifest profile mismatch")
        if scene_manifest.get("scene_sha256") != _sha256(scene_path):
            raise ValueError("decrypted scene does not match its authenticated manifest")
        if scene_manifest.get("timeline", {}).get("frame_count") != 144:
            raise ValueError("scene manifest timeline mismatch")
        scene_fingerprint = scene_manifest.get("scene_spec_fingerprint_sha256")
        if not isinstance(scene_fingerprint, str) or len(scene_fingerprint) != 64:
            raise ValueError("scene fingerprint is missing")
        expected_size = (640, 360) if profile == "preview" else (1920, 1080)
        settings_fingerprint = fingerprint({
            "profile": profile, "resolution": list(expected_size), "engine": engine,
            "samples": samples if engine == "CYCLES" else None,
            "frame_rate": 24, "frame_start": 1, "frame_end": 144,
            "blender_version": scene_manifest.get("blender_version"),
        })

        receipts = _load_worker_receipts(chunks_dir)
        archive_receipts = []
        for worker_id, receipt in sorted(receipts.items()):
            archive = Path(chunks_dir) / f"chunk-{worker_id}.tar.age"
            if archive.is_symlink() or not archive.is_file():
                continue
            tar_path = work / f"{worker_id}.tar.gz"
            try:
                decrypt_file(archive, tar_path, identity)
                extracted = safe_extract_frame_archive(tar_path, frames_dir, allowed_frames=set(receipt["frames"]))
                expected_hashes = receipt.get("frame_sha256", {})
                for item in extracted:
                    if expected_hashes and expected_hashes.get(str(item["frame"])) != item["sha256"]:
                        raise SecureOutputError("frame archive hash does not match worker receipt")
                archive_receipts.append({
                    "worker_id": worker_id,
                    "frames": sorted(receipt["frames"]),
                    "frame_count": len(extracted),
                    "archive_verified": True,
                })
            except (OSError, ValueError, subprocess.CalledProcessError, json.JSONDecodeError):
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
            raise ValueError(
                f"bounded local recovery would require {len(retry_frames)} frames; "
                f"limit is {max_recovery_frames}. Rerun the failed matrix chunks instead."
            )
        recovery_timing = work / "recovery-timing.json"
        if retry_frames:
            command = [
                blender_bin, "-b", str(scene_path), "--python-exit-code", "17",
                "--python", "scripts/rendering/render_chunk.py", "--",
                "--scene", str(scene_path), "--output-dir", str(frames_dir),
                "--frames", ",".join(str(frame) for frame in retry_frames),
                "--profile", profile, "--engine", engine, "--samples", str(samples),
                "--replace-existing", "--timing-report", str(recovery_timing),
            ]
            subprocess.run(command, check=True, capture_output=True, text=True)

        final_inventory = scan_inventory(frames_dir, expected_frames, **fingerprints)
        if final_inventory["missing_frames"] or final_inventory["invalid_frames"] or len(final_inventory["frames"]) != 144:
            raise ValueError("final frame inventory is incomplete or invalid after bounded recovery")

        video_path = work / "final.mp4"
        video_receipt = assemble_video(
            frames_dir, video_path, profile,
            ffmpeg_bin=ffmpeg_bin, ffprobe_bin=ffprobe_bin,
        )
        encrypted_receipt = encrypt_file(video_path, output_dir / "final.mp4.age", recipient)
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
            "recovery": {"frames_rerendered": retry_frames, "max_retries": 1, "max_local_recovery_frames": max_recovery_frames},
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
    parser.add_argument("--identity", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--profile", choices=("preview", "final"), required=True)
    parser.add_argument("--engine", choices=("CYCLES", "BLENDER_EEVEE_NEXT"), required=True)
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--blender", required=True)
    parser.add_argument("--ffmpeg", required=True)
    parser.add_argument("--ffprobe", required=True)
    parser.add_argument("--job", type=Path, default=DEFAULT_JOB)
    parser.add_argument("--max-recovery-frames", type=int, default=36)
    args = parser.parse_args()
    report = finalize_production(
        scene_encrypted=args.scene_encrypted,
        scene_manifest_encrypted=args.scene_manifest_encrypted,
        chunks_dir=args.chunks_dir,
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
