import argparse
import json
import sys
from pathlib import Path
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
parser = argparse.ArgumentParser()
parser.add_argument("--reference-dir", required=True)
parser.add_argument("--candidate-dir", required=True)
parser.add_argument("--report", required=True)
ns = parser.parse_args(args)
ref_dir = Path(ns.reference_dir).resolve()
cand_dir = Path(ns.candidate_dir).resolve()
per_frame = []
total_abs = 0.0
total_channels = 0
within_channels = 0
for frame in range(1, 25):
    ref_path = ref_dir / f"frame_{frame:04d}.png"
    cand_path = cand_dir / f"frame_{frame:04d}.png"
    if not ref_path.is_file() or not cand_path.is_file():
        raise RuntimeError(f"Missing reference or candidate frame {frame}.")
    ref = bpy.data.images.load(str(ref_path), check_existing=False)
    cand = bpy.data.images.load(str(cand_path), check_existing=False)
    if tuple(ref.size) != (640, 360) or tuple(cand.size) != (640, 360):
        raise RuntimeError(f"Frame {frame} has an unexpected image size.")
    rp = list(ref.pixels)
    cp = list(cand.pixels)
    if len(rp) != len(cp) or len(rp) != 640 * 360 * 4:
        raise RuntimeError(f"Frame {frame} decoded to an unexpected pixel count.")
    frame_abs = 0.0
    frame_channels = 0
    frame_within = 0
    for i in range(0, len(rp), 4):
        for channel in range(3):
            delta = abs(rp[i + channel] - cp[i + channel])
            frame_abs += delta
            frame_channels += 1
            if delta <= 3.0 / 255.0:
                frame_within += 1
    mean = frame_abs / frame_channels
    within = frame_within / frame_channels
    per_frame.append({"frame": frame, "mean_abs_rgb": mean, "fraction_channels_within_3_over_255": within})
    total_abs += frame_abs
    total_channels += frame_channels
    within_channels += frame_within
    bpy.data.images.remove(ref)
    bpy.data.images.remove(cand)
mean_all = total_abs / total_channels
within_all = within_channels / total_channels
passed = mean_all <= 1.0 / 255.0 and within_all >= 0.99
report = {"frames_compared": len(per_frame), "mean_abs_rgb": mean_all, "fraction_channels_within_3_over_255": within_all, "tolerances": {"mean_abs_rgb_max": 1.0 / 255.0, "fraction_within_3_over_255_min": 0.99}, "passed": passed, "per_frame": per_frame}
Path(ns.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
if not passed:
    raise RuntimeError("Clean reproduction exceeded the approved visual tolerance.")
print(json.dumps({k: report[k] for k in ("frames_compared", "mean_abs_rgb", "fraction_channels_within_3_over_255", "passed")}))
