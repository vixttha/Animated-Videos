from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.frame_inventory import inspect_frame


def parse_frames(value: str) -> list[int]:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("frame list must not be empty")
    tokens = value.split(",")
    if any(not token.strip() for token in tokens):
        raise ValueError("frame list contains an empty token")
    try:
        frames = [int(token.strip()) for token in tokens]
    except ValueError as exc:
        raise ValueError("frame list must contain integers") from exc
    if len(frames) != len(set(frames)):
        raise ValueError("frame list must not contain duplicates")
    if any(frame < 1 or frame > 144 for frame in frames):
        raise ValueError("frame numbers must be between 1 and 144")
    return sorted(frames)


def render_frames(
    scene_path: Path,
    output_dir: Path,
    frames: list[int],
    profile: str,
    *,
    engine: str = "CYCLES",
    samples: int = 16,
    denoising: bool | None = None,
    timing_report: Path | None = None,
    replace_existing: bool = False,
) -> dict:
    import bpy

    if profile not in {"preview", "final"}:
        raise ValueError("profile must be preview or final")
    if engine not in {"CYCLES", "BLENDER_EEVEE_NEXT"}:
        raise ValueError("unsupported render engine")
    if type(samples) is not int or not 1 <= samples <= 256:
        raise ValueError("samples must be an integer between 1 and 256")
    if denoising is not None and type(denoising) is not bool:
        raise ValueError("denoising must be true, false or omitted")
    if not frames or any(type(frame) is not int or not 1 <= frame <= 144 for frame in frames):
        raise ValueError("render frame list must contain valid frames")
    if len(frames) != len(set(frames)):
        raise ValueError("render frame list must not contain duplicates")
    selected_denoising = profile == "final" if denoising is None else denoising
    expected_size = (640, 360) if profile == "preview" else (1920, 1080)
    raw_scene_path = Path(scene_path)
    raw_output_dir = Path(output_dir)
    if raw_scene_path.is_symlink() or not raw_scene_path.is_file():
        raise ValueError("scene file must be a regular non-symlink file")
    if raw_output_dir.is_symlink():
        raise ValueError("render output directory must not be a symlink")
    scene_path = raw_scene_path.resolve()
    output_dir = raw_output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(scene_path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    scene.render.engine = engine
    if scene.camera is None:
        raise ValueError("scene must contain an active camera")
    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.seed = 41
        scene.cycles.use_denoising = selected_denoising
        scene.cycles.use_adaptive_sampling = False
    scene.render.threads_mode = "AUTO"
    scene.render.resolution_x, scene.render.resolution_y = expected_size
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 144
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 100
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    receipts = []
    for frame in frames:
        output = output_dir / f"frame_{frame:04d}.png"
        if output.is_symlink():
            raise ValueError(f"refusing to write through a frame symlink: {frame}")
        if output.exists() and not replace_existing:
            raise ValueError(f"refusing to overwrite existing frame {frame}")
        scene.frame_set(frame)
        scene.render.filepath = str(output.with_suffix(""))
        started = time.monotonic()
        bpy.ops.render.render(write_still=True)
        elapsed = time.monotonic() - started
        receipt = inspect_frame(output, frame, expected_size)
        receipt["seconds"] = round(elapsed, 4)
        receipts.append(receipt)
    report = {
        "status": "rendered",
        "film_id": "AV-0001",
        "profile": profile,
        "engine": engine,
        "samples": samples if engine == "CYCLES" else None,
        "denoising": selected_denoising if engine == "CYCLES" else None,
        "frames": receipts,
        "frame_count": len(receipts),
        "max_frame_seconds": max(item["seconds"] for item in receipts),
        "mean_frame_seconds": round(sum(item["seconds"] for item in receipts) / len(receipts), 4),
    }
    if timing_report:
        Path(timing_report).parent.mkdir(parents=True, exist_ok=True)
        Path(timing_report).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a bounded AV-0001 frame chunk.")
    parser.add_argument("--scene", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--frames", required=True)
    parser.add_argument("--profile", choices=("preview", "final"), required=True)
    parser.add_argument("--engine", choices=("CYCLES", "BLENDER_EEVEE_NEXT"), default="CYCLES")
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--denoising", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--timing-report", type=Path)
    parser.add_argument("--replace-existing", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    report = render_frames(args.scene, args.output_dir, parse_frames(args.frames), args.profile, engine=args.engine, samples=args.samples, denoising=args.denoising, timing_report=args.timing_report, replace_existing=args.replace_existing)
    print(json.dumps({"status": report["status"], "frame_count": report["frame_count"], "max_frame_seconds": report["max_frame_seconds"], "mean_frame_seconds": report["mean_frame_seconds"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
