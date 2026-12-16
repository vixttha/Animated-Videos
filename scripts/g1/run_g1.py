from __future__ import annotations
import argparse
import hashlib
import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

from png_to_ppm import convert_png_to_ppm, decode_png_rgb8

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts" / "g1"
BART_UPSTREAM = "e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb"
BART_CONSUMER = "fae54ebc84eddf921277b92e5afb9b2305bc9f41"
BLENDER_VERSION = "5.2.5"
BLENDER_SHA256 = "6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204"


def blender_version_matches(actual: str, expected: str) -> bool:
    """Match Blender's numeric release while permitting its official LTS suffix."""
    tokens = actual.strip().split()
    return tokens == [expected] or tokens == [expected, "LTS"]

def ffmpeg_full_decode_command(ffmpeg: str, video: Path) -> list[str]:
    """Decode the complete MP4 and use the already-enabled MPEG-4 encoder for null output."""
    return [ffmpeg, "-v", "error", "-i", str(video), "-c:v", "mpeg4", "-f", "null", "/dev/null"]



def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, *, cwd=None, capture=False):
    result = subprocess.run(
        [str(x) for x in cmd], cwd=cwd, text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None, check=True,
    )
    return result.stdout if capture else ""


def max_child_rss_mib() -> float:
    # Linux ru_maxrss is KiB; this workflow is restricted to ubuntu-24.04.
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024.0


def png_info(path: Path):
    width, height, rgb = decode_png_rgb8(path.read_bytes(), expected_size=(640, 360))
    return {
        "width": width,
        "height": height,
        "bit_depth": 8,
        "color_type": "RGB",
        "decoded_bytes": len(rgb),
    }


def validate_frames(frame_dir: Path):
    records = []
    expected_names = {f"frame_{i:04d}.png" for i in range(1, 25)}
    for frame in range(1, 25):
        path = frame_dir / f"frame_{frame:04d}.png"
        if not path.is_file():
            raise RuntimeError(f"Missing frame {frame}")
        info = png_info(path)
        records.append({"frame": frame, "sha256": sha256(path), "size_bytes": path.stat().st_size, **info})
    extras = [p.name for p in frame_dir.glob("frame_*.png") if p.name not in expected_names]
    if extras:
        raise RuntimeError(f"Unexpected frame files: {extras}")
    return records



def convert_frames_to_ppm(frame_dir: Path, ppm_dir: Path):
    expected_names = {f"frame_{i:04d}.ppm" for i in range(1, 25)}
    if ppm_dir.exists() and any(ppm_dir.iterdir()):
        raise RuntimeError(f"PPM intermediate directory is not empty: {ppm_dir}")
    ppm_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for frame in range(1, 25):
        png_path = frame_dir / f"frame_{frame:04d}.png"
        ppm_path = ppm_dir / f"frame_{frame:04d}.ppm"
        info = convert_png_to_ppm(png_path, ppm_path, expected_size=(640, 360))
        records.append({
            "frame": frame,
            "png_sha256": sha256(png_path),
            "ppm_sha256": sha256(ppm_path),
            **info,
        })
    extras = [p.name for p in ppm_dir.iterdir() if p.name not in expected_names]
    if extras:
        raise RuntimeError(f"Unexpected PPM intermediate files: {extras}")
    return records


def canonical_fingerprint(inputs, settings):
    payload = json.dumps({"inputs": inputs, "settings": settings}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(payload).hexdigest()


def validate_manifest(manifest):
    actual = canonical_fingerprint(manifest["inputs"], manifest["settings"])
    if actual != manifest.get("fingerprint_sha256"):
        raise RuntimeError("Manifest fingerprint mismatch")
    return actual


def blender_call(blender, script, args):
    run([blender, "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "17", "--python", script, "--", *args])


def bart_call(workspace, blender, *args):
    output = run([sys.executable, "-m", "blender_agent", "--workspace", str(workspace), "--blender", str(blender), *args], cwd=ROOT, capture=True)
    return json.loads(output)


def build_assets_and_scene(out: Path, blender: str):
    workspace = out / "workspace"
    reports = out / "reports"
    frames = out / "frames"
    workspace.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    frames.mkdir(parents=True, exist_ok=True)
    bart_source = ROOT / "vendor" / "BART"
    pin = json.loads((bart_source / "INSTALLATION-PIN.json").read_text(encoding="utf-8"))
    if pin.get("upstream_commit") != BART_UPSTREAM:
        raise RuntimeError("BART upstream source pin mismatch")
    receipts = {}
    receipts["create"] = bart_call(workspace, blender, "create", "cube", "source-cube.stl", "--size", "1")
    original = workspace / "source-cube.stl"
    original_hash = sha256(original)
    receipts["inspect_original"] = bart_call(workspace, blender, "inspect", "source-cube.stl")
    receipts["repair_candidate"] = bart_call(workspace, blender, "repair", "source-cube.stl", "repair-candidate.stl")
    receipts["inspect_repaired"] = bart_call(workspace, blender, "inspect", "repair-candidate.stl")
    if sha256(original) != original_hash:
        raise RuntimeError("BART modified the authoritative original STL")
    receipts["convert_to_blend"] = bart_call(workspace, blender, "convert", "repair-candidate.stl", "cube.blend")
    scene = workspace / "scene.blend"
    scene_report = reports / "scene-report.json"
    blender_call(blender, SCRIPTS / "prepare_scene.py", ["--source-blend", str(workspace / "cube.blend"), "--scene-out", str(scene), "--report", str(scene_report)])
    scene_data = json.loads(scene_report.read_text(encoding="utf-8"))
    if not blender_version_matches(scene_data["blender_version"], BLENDER_VERSION):
        raise RuntimeError(f"Unexpected Blender runtime version: {scene_data['blender_version']!r}")
    if not scene_data["linear_interpolation_verified"]:
        raise RuntimeError("Linear animation interpolation not verified")
    return workspace, reports, frames, scene, scene_data, receipts, original_hash


def render_all(blender, scene, frames, timing_report):
    blender_call(blender, SCRIPTS / "render_frames.py", ["--scene", str(scene), "--output-dir", str(frames), "--frames", ",".join(map(str, range(1, 25))), "--timing-report", str(timing_report)])


def primary(out: Path, blender: str):
    start = time.monotonic()
    workspace, reports, frames, scene, scene_data, receipts, original_hash = build_assets_and_scene(out, blender)
    initial_timing = reports / "initial-render-timing.json"
    render_all(blender, scene, frames, initial_timing)
    initial_frames = validate_frames(frames)
    initial_hashes = {record["frame"]: record["sha256"] for record in initial_frames}
    for number in (5, 12, 19):
        (frames / f"frame_{number:04d}.png").unlink()
    recovery_timing = reports / "recovery-render-timing.json"
    blender_call(blender, SCRIPTS / "render_frames.py", ["--scene", str(scene), "--output-dir", str(frames), "--frames", "5,12,19", "--timing-report", str(recovery_timing)])
    final_frames = validate_frames(frames)
    final_hashes = {record["frame"]: record["sha256"] for record in final_frames}
    retained_unchanged = all(final_hashes[number] == initial_hashes[number] for number in range(1, 25) if number not in (5, 12, 19))
    if not retained_unchanged:
        raise RuntimeError("Selective recovery changed a retained frame")
    if not all(final_hashes[number] for number in (5, 12, 19)):
        raise RuntimeError("Selective recovery did not regenerate all requested frames")

    ppm_dir = out / "ppm-intermediates"
    ppm_records = convert_frames_to_ppm(frames, ppm_dir)
    (reports / "ppm-conversion.json").write_text(
        json.dumps({"format": "PPM P6", "lossless_rgb8": True, "temporary_only": True, "frames": ppm_records}, indent=2) + "\n",
        encoding="utf-8",
    )

    ffmpeg = os.environ.get("FFMPEG_BIN", shutil.which("ffmpeg"))
    ffprobe = os.environ.get("FFPROBE_BIN", shutil.which("ffprobe"))
    if not ffmpeg or not ffprobe:
        raise RuntimeError("Pinned FFmpeg/FFprobe build is unavailable")
    ffmpeg_version = run([ffmpeg, "-version"], capture=True).splitlines()[0]
    ffmpeg_buildconf = run([ffmpeg, "-buildconf"], capture=True)
    forbidden_flags = ("--enable-gpl", "--enable-nonfree", "--enable-zlib", "--enable-lib")
    if any(flag in ffmpeg_buildconf for flag in forbidden_flags) or "--disable-zlib" not in ffmpeg_buildconf:
        raise RuntimeError("FFmpeg build unexpectedly enables GPL, nonfree, zlib, or external libraries")
    if "ffmpeg version 9.1" not in ffmpeg_version:
        raise RuntimeError(f"Unexpected FFmpeg version: {ffmpeg_version}")
    encoders = run([ffmpeg, "-hide_banner", "-encoders"], capture=True)
    if "mpeg4" not in encoders:
        raise RuntimeError("FFmpeg native MPEG-4 encoder is unavailable")
    decoders = run([ffmpeg, "-hide_banner", "-decoders"], capture=True)
    if not any(len(parts := line.split()) > 1 and parts[1] == "ppm" for line in decoders.splitlines()):
        raise RuntimeError("FFmpeg built-in PPM decoder is unavailable")
    video = out / "g1-smoke-test.mp4"
    run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-framerate", "24", "-start_number", "1", "-i", str(ppm_dir / "frame_%04d.ppm"), "-frames:v", "24", "-c:v", "mpeg4", "-q:v", "2", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video)])
    probe = json.loads(run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames", "-show_entries", "format=duration", "-of", "json", str(video)], capture=True))
    stream = probe["streams"][0]
    duration = float(probe["format"]["duration"])
    if (stream.get("codec_name"), stream.get("width"), stream.get("height"), stream.get("r_frame_rate"), stream.get("nb_frames")) != ("mpeg4", 640, 360, "24/1", "24") or abs(duration - 1.0) > 1 / 24:
        raise RuntimeError(f"MP4 metadata mismatch: {probe}")
    run(ffmpeg_full_decode_command(ffmpeg, video))
    shutil.rmtree(ppm_dir)
    if ppm_dir.exists():
        raise RuntimeError("Temporary PPM intermediates were not removed after encoding")

    inputs = {
        "pipeline_commit": os.environ.get("GITHUB_SHA", "unknown"),
        "bart_consumer_commit": BART_CONSUMER,
        "bart_upstream_commit": BART_UPSTREAM,
        "bart_package_version": "0.0.3",
        "python_version": platform.python_version(),
        "blender_version": BLENDER_VERSION,
        "blender_archive_sha256": BLENDER_SHA256,
        "ffmpeg_version": "9.1",
        "ffmpeg_source_sha256": os.environ.get("FFMPEG_SOURCE_SHA256", "unknown"),
        "ffmpeg_binary_sha256": os.environ.get("FFMPEG_BINARY_SHA256", "unknown"),
        "ffprobe_binary_sha256": os.environ.get("FFPROBE_BINARY_SHA256", "unknown"),
        "ffmpeg_configure": os.environ.get("FFMPEG_CONFIGURE", "unknown"),
        "ffmpeg_build_script_sha256": sha256(SCRIPTS / "build_ffmpeg.sh"),
        "ffmpeg_license_verifier_sha256": sha256(SCRIPTS / "verify_ffmpeg_license.py"),
        "png_to_ppm_script_sha256": sha256(SCRIPTS / "png_to_ppm.py"),
        "scene_script_sha256": sha256(SCRIPTS / "prepare_scene.py"),
        "render_script_sha256": sha256(SCRIPTS / "render_frames.py"),
        "compare_script_sha256": sha256(SCRIPTS / "compare_frames.py"),
        "runner_class": "ubuntu-24.04-x64",
    }
    settings = {"resolution": [640, 360], "fps": 24, "frames": [1, 24], "frame_count": 24, "engine": "Cycles CPU", "samples": 16, "seed": 123, "denoising": False, "adaptive_sampling": False, "rotation_degrees": [0, 90], "interpolation": "LINEAR", "cache": "none", "output": "Authoritative PNG RGB 8-bit; lossless temporary PPM P6 intermediates; MP4 MPEG-4 Part 2; no audio"}
    fingerprint = canonical_fingerprint(inputs, settings)
    manifest = {"schema_version": 1, "inputs": inputs, "settings": settings, "fingerprint_sha256": fingerprint, "runner": {"os": platform.platform(), "arch": platform.machine(), "image_os": os.environ.get("ImageOS"), "image_version": os.environ.get("ImageVersion"), "run_id": os.environ.get("GITHUB_RUN_ID")}}
    if validate_manifest(manifest) != fingerprint:
        raise RuntimeError("Primary manifest self-validation failed")
    altered = json.loads(json.dumps(manifest))
    altered["settings"]["resolution"][0] = 641
    try:
        validate_manifest(altered)
    except RuntimeError:
        mismatch_rejected = True
    else:
        mismatch_rejected = False
    if not mismatch_rejected:
        raise RuntimeError("Fingerprint failed to reject a changed resolution")

    (reports / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (reports / "frame-hashes.json").write_text(json.dumps(final_frames, indent=2) + "\n", encoding="utf-8")
    timing_initial_data = json.loads(initial_timing.read_text())
    timing_recovery_data = json.loads(recovery_timing.read_text())
    max_frame_seconds = max(x["seconds"] for x in timing_initial_data["frames"] + timing_recovery_data["frames"])
    if max_frame_seconds > 20:
        raise RuntimeError(f"Measured frame render time exceeded 20s: {max_frame_seconds}")
    peak_rss = max_child_rss_mib()
    if peak_rss > 4096:
        raise RuntimeError(f"Peak child RSS exceeded 4 GiB: {peak_rss:.1f} MiB")
    report = {
        "status": "primary_passed",
        "elapsed_seconds": time.monotonic() - start,
        "peak_child_rss_mib": peak_rss,
        "bart_receipts": receipts,
        "original_source_sha256": original_hash,
        "repair_candidate_sha256": sha256(workspace / "repair-candidate.stl"),
        "repair_comparison": {"original_inspection": receipts["inspect_original"], "candidate_inspection": receipts["inspect_repaired"], "improvement_claimed": False},
        "scene": scene_data,
        "frame_count": len(final_frames),
        "selective_recovery": {"regenerated": [5, 12, 19], "retained_21_hashes_unchanged": retained_unchanged},
        "ppm_conversion": {"status": "lossless_rgb8_to_ppm_p6", "temporary_only": True, "frame_count": len(ppm_records), "frames": ppm_records},
        "fingerprint_sha256": fingerprint,
        "mismatched_fingerprint_rejected": mismatch_rejected,
        "max_frame_render_seconds": max_frame_seconds,
        "ffmpeg_version": ffmpeg_version,
        "ffmpeg_source_sha256": inputs["ffmpeg_source_sha256"],
        "ffprobe": probe,
        "full_decode": "passed",
        "video_sha256": sha256(video),
        "video_size_bytes": video.stat().st_size,
    }
    (reports / "primary-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "fingerprint": fingerprint, "frame_count": 24, "video": str(video), "selective_recovery": report["selective_recovery"], "max_frame_render_seconds": max_frame_seconds}))


def reproduce(out: Path, blender: str, reference_dir: Path, reference_manifest_path: Path):
    start = time.monotonic()
    manifest = json.loads(reference_manifest_path.read_text(encoding="utf-8"))
    fingerprint = validate_manifest(manifest)
    expected = manifest["inputs"]
    current = {
        "pipeline_commit": os.environ.get("GITHUB_SHA", "unknown"),
        "bart_consumer_commit": BART_CONSUMER,
        "bart_upstream_commit": BART_UPSTREAM,
        "bart_package_version": "0.0.3",
        "python_version": platform.python_version(),
        "blender_version": BLENDER_VERSION,
        "blender_archive_sha256": BLENDER_SHA256,
        "scene_script_sha256": sha256(SCRIPTS / "prepare_scene.py"),
        "render_script_sha256": sha256(SCRIPTS / "render_frames.py"),
        "compare_script_sha256": sha256(SCRIPTS / "compare_frames.py"),
        "ffmpeg_build_script_sha256": sha256(SCRIPTS / "build_ffmpeg.sh"),
        "ffmpeg_license_verifier_sha256": sha256(SCRIPTS / "verify_ffmpeg_license.py"),
        "png_to_ppm_script_sha256": sha256(SCRIPTS / "png_to_ppm.py"),
        "runner_class": "ubuntu-24.04-x64",
    }
    for key, value in current.items():
        if expected.get(key) != value:
            raise RuntimeError(f"Clean reproduction input mismatch for {key}: {expected.get(key)} != {value}")
    _, reports, frames, scene, scene_data, receipts, original_hash = build_assets_and_scene(out, blender)
    timing = reports / "reproduction-render-timing.json"
    render_all(blender, scene, frames, timing)
    reproduced = validate_frames(frames)
    timing_data = json.loads(timing.read_text(encoding="utf-8"))
    max_frame_seconds = max(x["seconds"] for x in timing_data["frames"])
    if max_frame_seconds > 20:
        raise RuntimeError(f"Clean reproduction frame render time exceeded 20s: {max_frame_seconds}")
    blender_call(blender, SCRIPTS / "compare_frames.py", ["--reference-dir", str(reference_dir), "--candidate-dir", str(frames), "--report", str(reports / "reproduction-compare.json")])
    comparison = json.loads((reports / "reproduction-compare.json").read_text(encoding="utf-8"))
    if not comparison["passed"]:
        raise RuntimeError("Clean reproduction comparison failed")
    peak_rss = max_child_rss_mib()
    if peak_rss > 4096:
        raise RuntimeError(f"Clean reproduction peak child RSS exceeded 4 GiB: {peak_rss:.1f} MiB")
    report = {"status": "reproduction_passed", "elapsed_seconds": time.monotonic() - start, "peak_child_rss_mib": peak_rss, "max_frame_render_seconds": max_frame_seconds, "reference_fingerprint_sha256": fingerprint, "fresh_frame_count": len(reproduced), "original_source_sha256": original_hash, "scene": scene_data, "comparison": comparison}
    (reports / "reproduction-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "reference_fingerprint": fingerprint, "frames": len(reproduced), "comparison_passed": comparison["passed"]}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["primary", "reproduce"], required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--reference-dir")
    parser.add_argument("--reference-manifest")
    args = parser.parse_args()
    out = Path(args.output_root).resolve()
    out.mkdir(parents=True, exist_ok=True)
    blender = os.environ["BLENDER_BIN"]
    if args.mode == "primary":
        primary(out, blender)
    else:
        if not args.reference_dir or not args.reference_manifest:
            raise RuntimeError("Reproduction requires --reference-dir and --reference-manifest")
        reproduce(out, blender, Path(args.reference_dir).resolve(), Path(args.reference_manifest).resolve())


if __name__ == "__main__":
    main()
