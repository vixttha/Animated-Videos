from __future__ import annotations

from collections.abc import Mapping, Sequence


def build_resume_plan(
    expected_frames: Sequence[int],
    verified_frames: Sequence[int],
    failed_worker_frames: Sequence[int],
    retry_counts: Mapping[int, int],
    max_retries: int = 2,
) -> dict:
    expected = list(expected_frames)
    verified = list(verified_frames)
    failed = list(failed_worker_frames)
    if not expected or len(expected) != len(set(expected)) or any(type(frame) is not int or frame < 1 for frame in expected):
        raise ValueError("expected_frames must be unique positive frame numbers")
    if any(type(frame) is not int or frame < 1 for frame in verified + failed):
        raise ValueError("worker receipts must contain positive integer frame numbers")
    if len(verified) != len(set(verified)) or len(failed) != len(set(failed)):
        raise ValueError("worker receipts must not contain duplicate frames")
    expected_set = set(expected)
    verified_set = set(verified)
    failed_set = set(failed)
    if not verified_set.issubset(expected_set) or not failed_set.issubset(expected_set):
        raise ValueError("worker receipt contains an unexpected frame")
    if verified_set & failed_set:
        raise ValueError("a frame cannot be both verified and failed")
    if type(max_retries) is not int or max_retries < 0:
        raise ValueError("max_retries must be a nonnegative integer")
    if not isinstance(retry_counts, Mapping):
        raise ValueError("retry_counts must be a frame-to-attempt mapping")
    if any(type(frame) is not int or frame not in expected_set for frame in retry_counts):
        raise ValueError("retry counts contain an unexpected frame")
    if any(type(attempts) is not int or attempts < 0 for attempts in retry_counts.values()):
        raise ValueError("retry counts must be nonnegative integers")

    missing = [frame for frame in expected if frame not in verified_set]
    retry = []
    terminal = []
    for frame in missing:
        attempts = retry_counts.get(frame, 0)
        if attempts < max_retries:
            retry.append(frame)
        else:
            terminal.append(frame)
    return {
        "retain_frames": sorted(verified),
        "retry_frames": sorted(retry),
        "terminal_failures": sorted(terminal),
        "max_retries": max_retries,
    }
