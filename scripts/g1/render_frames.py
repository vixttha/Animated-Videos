import argparse
import json
import sys
import time
from pathlib import Path
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
parser = argparse.ArgumentParser()
parser.add_argument("--scene", required=True)
parser.add_argument("--output-dir", required=True)
parser.add_argument("--frames", required=True, help="Comma-separated frame numbers")
parser.add_argument("--timing-report")
ns = parser.parse_args(args)
scene_path = Path(ns.scene).resolve()
out_dir = Path(ns.output_dir).resolve()
out_dir.mkdir(parents=True, exist_ok=True)
frames = [int(x) for x in ns.frames.split(",") if x.strip()]
if not frames or len(set(frames)) != len(frames) or any(f < 1 or f > 24 for f in frames):
    raise RuntimeError("Frame list must contain unique frame numbers from 1 through 24.")
bpy.ops.wm.open_mainfile(filepath=str(scene_path), load_ui=False, use_scripts=False)
scene = bpy.context.scene
if scene.render.resolution_x != 640 or scene.render.resolution_y != 360 or scene.render.fps != 24:
    raise RuntimeError("Saved scene settings do not match the G1 frame profile.")
if scene.render.engine != "CYCLES" or scene.cycles.device != "CPU":
    raise RuntimeError("Saved scene is not configured for Cycles CPU rendering.")
timings = []
for frame in frames:
    scene.frame_set(frame)
    scene.render.filepath = str(out_dir / f"frame_{frame:04d}")
    start = time.monotonic()
    bpy.ops.render.render(write_still=True)
    elapsed = time.monotonic() - start
    output = out_dir / f"frame_{frame:04d}.png"
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"Frame {frame} was not written.")
    timings.append({"frame": frame, "seconds": elapsed, "size_bytes": output.stat().st_size})
if ns.timing_report:
    Path(ns.timing_report).write_text(json.dumps({"frames": timings}, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"rendered_frames": frames, "max_frame_seconds": max(x["seconds"] for x in timings)}))
