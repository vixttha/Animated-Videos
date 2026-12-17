from __future__ import annotations

import math
from collections.abc import Mapping, Sequence


def build_plan(
    frame_numbers: Sequence[int],
    timing_samples: Mapping[int, float] | None,
    *,
    max_runners: int = 8,
    github_concurrency_limit: int = 20,
    target_job_seconds: int = 2400,
    job_timeout_seconds: int = 19800,
) -> dict:
    frames = list(frame_numbers)
    if not frames or any(type(frame) is not int or frame < 1 for frame in frames):
        raise ValueError("frame_numbers must contain positive integers")
    if len(frames) != len(set(frames)):
        raise ValueError("frame_numbers must be unique")
    if max_runners < 1 or github_concurrency_limit < 1 or target_job_seconds < 1:
        raise ValueError("runner and timing limits must be positive")
    if job_timeout_seconds < 1 or job_timeout_seconds >= 21600:
        raise ValueError("job_timeout_seconds must remain below GitHub's six-hour limit")

    samples = dict(timing_samples or {})
    if any(type(frame) is not int or frame < 1 for frame in samples):
        raise ValueError("timing sample frame IDs must be positive integers")
    if any(not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or seconds <= 0 for seconds in samples.values()):
        raise ValueError("frame timing samples must be finite positive seconds")

    if samples:
        ordered = sorted(float(value) for value in samples.values())
        median = ordered[len(ordered) // 2] if len(ordered) % 2 else (ordered[len(ordered) // 2 - 1] + ordered[len(ordered) // 2]) / 2
        estimates = {frame: float(samples.get(frame, median)) for frame in frames}
        total_seconds = sum(estimates.values())
        desired = max(1, math.ceil(total_seconds / target_job_seconds))
        worker_count = min(len(frames), max_runners, github_concurrency_limit, 8, desired)
    else:
        estimates = {frame: 1.0 for frame in frames}
        worker_count = min(len(frames), max_runners, github_concurrency_limit, 8)
        total_seconds = float(len(frames))

    bins = [{"worker_id": f"worker-{index + 1:02d}", "frames": [], "estimated_seconds": 0.0} for index in range(worker_count)]
    for frame in sorted(frames, key=lambda item: (-estimates[item], item)):
        target = min(bins, key=lambda item: (item["estimated_seconds"], item["worker_id"]))
        target["frames"].append(frame)
        target["estimated_seconds"] += estimates[frame]

    chunks = []
    for item in bins:
        item["frames"].sort()
        chunks.append({
            "worker_id": item["worker_id"],
            "frames": item["frames"],
            "estimated_seconds": round(item["estimated_seconds"], 3),
        })
    max_estimated = max(chunk["estimated_seconds"] for chunk in chunks)
    if max_estimated > job_timeout_seconds:
        raise ValueError("estimated chunk duration exceeds the bounded GitHub-hosted job timeout")

    return {
        "schema_version": "1.0.0",
        "frame_count": len(frames),
        "worker_count": worker_count,
        "max_parallel": min(worker_count, 8, github_concurrency_limit),
        "github_free_concurrency_ceiling": github_concurrency_limit,
        "job_timeout_seconds": job_timeout_seconds,
        "target_job_seconds": target_job_seconds,
        "estimated_total_seconds": round(total_seconds, 3),
        "estimated_max_chunk_seconds": round(max_estimated, 3),
        "chunks": chunks,
    }
