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
    frame_size_samples: Mapping[int, int] | None = None,
    max_chunk_bytes: int | None = None,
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
    if max_chunk_bytes is not None and (type(max_chunk_bytes) is not int or max_chunk_bytes < 1):
        raise ValueError("max_chunk_bytes must be a positive integer")
    size_samples = dict(frame_size_samples or {})
    if any(type(frame) is not int or frame < 1 for frame in size_samples):
        raise ValueError("frame size sample IDs must be positive integers")
    if any(type(size) is not int or size < 1 for size in size_samples.values()):
        raise ValueError("frame size samples must be positive integers")
    if size_samples and not set(size_samples).issubset(frames):
        raise ValueError("frame size samples must refer to planned frames")
    if max_chunk_bytes is not None and not size_samples:
        raise ValueError("a chunk byte ceiling requires measured frame size samples")

    samples = dict(timing_samples or {})
    if any(type(frame) is not int or frame < 1 for frame in samples):
        raise ValueError("timing sample frame IDs must be positive integers")
    if not set(samples).issubset(frames):
        raise ValueError("timing samples must refer to planned frames")
    if any(type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0 for seconds in samples.values()):
        raise ValueError("frame timing samples must be finite positive seconds")

    if samples:
        ordered = sorted(float(value) for value in samples.values())
        median = ordered[len(ordered) // 2] if len(ordered) % 2 else (ordered[len(ordered) // 2 - 1] + ordered[len(ordered) // 2]) / 2
        estimates = {frame: float(samples.get(frame, median)) for frame in frames}
    else:
        estimates = {frame: 1.0 for frame in frames}
    total_seconds = sum(estimates.values())
    if samples:
        desired = max(1, math.ceil(total_seconds / target_job_seconds))
    else:
        # Without timing evidence, use the configured bounded worker ceiling.
        # Production plans always supply measured benchmark timings.
        desired = min(len(frames), max_runners, github_concurrency_limit, 8)

    if size_samples:
        ordered_sizes = sorted(size_samples.values())
        median_size = ordered_sizes[len(ordered_sizes) // 2] if len(ordered_sizes) % 2 else (ordered_sizes[len(ordered_sizes) // 2 - 1] + ordered_sizes[len(ordered_sizes) // 2]) // 2
        size_estimates = {frame: int(size_samples.get(frame, median_size)) for frame in frames}
    else:
        size_estimates = {frame: 1 for frame in frames}
    total_bytes = sum(size_estimates.values())
    if max_chunk_bytes is not None:
        desired = max(desired, math.ceil(total_bytes / max_chunk_bytes))
    worker_count = min(len(frames), max_runners, github_concurrency_limit, 8, desired)

    bins = [{"worker_id": f"worker-{index + 1:02d}", "frames": [], "estimated_seconds": 0.0, "estimated_bytes": 0} for index in range(worker_count)]
    def normalized_frame_cost(frame: int) -> tuple[float, float, int]:
        time_cost = estimates[frame] / target_job_seconds
        byte_cost = size_estimates[frame] / max_chunk_bytes if max_chunk_bytes is not None else 0.0
        return (max(time_cost, byte_cost), time_cost, size_estimates[frame])
    for frame in sorted(frames, key=lambda item: (-normalized_frame_cost(item)[0], -estimates[item], -size_estimates[item], item)):
        def bin_load(item: dict) -> tuple[float, float, float, str]:
            time_load = item["estimated_seconds"] / target_job_seconds
            byte_load = item["estimated_bytes"] / max_chunk_bytes if max_chunk_bytes is not None else 0.0
            return (max(time_load, byte_load), time_load, byte_load, item["worker_id"])
        target = min(bins, key=bin_load)
        target["frames"].append(frame)
        target["estimated_seconds"] += estimates[frame]
        target["estimated_bytes"] += size_estimates[frame]

    chunks = []
    for item in bins:
        item["frames"].sort()
        chunks.append({
            "worker_id": item["worker_id"],
            "frames": item["frames"],
            "estimated_seconds": round(item["estimated_seconds"], 3),
            "estimated_bytes": item["estimated_bytes"],
        })
    max_estimated = max(chunk["estimated_seconds"] for chunk in chunks)
    max_bytes = max(chunk["estimated_bytes"] for chunk in chunks)
    if max_estimated > job_timeout_seconds:
        raise ValueError("estimated chunk duration exceeds the bounded GitHub-hosted job timeout")
    if max_chunk_bytes is not None and max_bytes > max_chunk_bytes:
        raise ValueError("estimated chunk artifact size exceeds the bounded per-worker byte ceiling")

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
        "estimated_total_bytes": total_bytes,
        "estimated_max_chunk_bytes": max_bytes,
        "max_chunk_bytes": max_chunk_bytes,
        "chunks": chunks,
    }
