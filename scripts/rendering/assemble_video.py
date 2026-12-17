from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from scripts.g1.png_to_ppm import convert_png_to_ppm


PROFILE_SIZES = {"preview": (640, 360), "final": (1920, 1080)}


def validate_probe(probe: dict[str, Any], profile: str) -> dict[str, Any]:
    if profile not in PROFILE_SIZES:
        raise ValueError("unknown output profile")
    streams = probe.get("streams")
    if type(streams) is not list or not streams:
        raise ValueError("video probe has no streams")
    if any(stream.get("codec_type") != "video" for stream in streams):
        raise ValueError("unexpected audio or non-video stream in silent AV-0001 output")
    if len(streams) != 1:
        raise ValueError("video must contain exactly one stream")
    stream = streams[0]
    width, height = PROFILE_SIZES[profile]
    expected = {
        "codec_type": "video",
        "codec_name": "mpeg4",
        "width": width,
        "height": height,
        "r_frame_rate": "24/1",
        "avg_frame_rate": "24/1",
        "nb_frames": "144",
    }
    for key, value in expected.items():
        if stream.get(key) != value:
            raise ValueError(f"video {key} mismatch: {stream.get(key)!r} != {value!r}")
    try:
        duration = float(probe["format"]["duration"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("video duration is missing or invalid") from exc
    if abs(duration - 6.0) > 1 / 24:
        raise ValueError(f"video duration mismatch: {duration}")
    return {"valid": True, "profile": profile, "width": width, "height": height, "frame_count": 144, "duration_seconds": duration, "fps": 24, "audio": False, "codec": "mpeg4"}


def build_ffmpeg_command(ffmpeg: str, frame_dir: Path, output_path: Path, profile: str) -> list[str]:
    if profile not in PROFILE_SIZES:
        raise ValueError("unknown output profile")
    return [
        str(ffmpeg), "-y", "-hide_banner", "-loglevel", "error",
        "-f", "image2", "-framerate", "24", "-start_number", "1",
        "-i", str(Path(frame_dir) / "frame_%04d.ppm"),
        "-frames:v", "144", "-an", "-c:v", "mpeg4", "-q:v", "2",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output_path),
    ]


def assemble_video(
    frame_dir: Path,
    output_path: Path,
    profile: str,
    *,
    ffmpeg_bin: str,
    ffprobe_bin: str,
    keep_intermediates: bool = False,
) -> dict[str, Any]:
    if profile not in PROFILE_SIZES:
        raise ValueError("unknown output profile")
    width, height = PROFILE_SIZES[profile]
    raw_frame_dir = Path(frame_dir)
    output_path = Path(output_path)
    if raw_frame_dir.is_symlink() or not raw_frame_dir.is_dir():
        raise ValueError("frame directory must be a real directory")
    if output_path.is_symlink() or output_path.exists():
        raise ValueError("video output path must not already exist or be a symlink")
    frame_dir = raw_frame_dir.resolve()
    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="animolume-ppm-") as temporary:
        ppm_dir = Path(temporary)
        png_hashes = []
        for frame in range(1, 145):
            source = frame_dir / f"frame_{frame:04d}.png"
            if source.is_symlink() or not source.is_file():
                raise ValueError(f"missing or unsafe frame {frame}")
            converted = convert_png_to_ppm(source, ppm_dir / f"frame_{frame:04d}.ppm", expected_size=(width, height))
            png_hashes.append({"frame": frame, "ppm_bytes": converted["ppm_bytes"]})
        command = build_ffmpeg_command(ffmpeg_bin, ppm_dir, output_path, profile)
        subprocess.run(command, check=True, capture_output=True, text=True)
        probe_command = [
            ffprobe_bin, "-v", "error", "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames:format=duration",
            "-of", "json", str(output_path),
        ]
        probe = json.loads(subprocess.run(probe_command, check=True, capture_output=True, text=True).stdout)
        validated = validate_probe(probe, profile)
        decode_command = [ffmpeg_bin, "-v", "error", "-i", str(output_path), "-c:v", "mpeg4", "-f", "null", "-"]
        subprocess.run(decode_command, check=True, capture_output=True, text=True)
    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise ValueError("FFmpeg did not produce a nonempty video")
    import hashlib
    digest = hashlib.sha256()
    with output_path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    digest = digest.hexdigest()
    return {**validated, "video_sha256": digest, "video_size_bytes": output_path.stat().st_size, "full_decode": "passed", "ppm_intermediates": "temporary_only", "frame_count_converted": len(png_hashes)}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--profile", choices=("preview", "final"), required=True)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()
    print(json.dumps(assemble_video(args.frames, args.output, args.profile, ffmpeg_bin=args.ffmpeg, ffprobe_bin=args.ffprobe), indent=2))
