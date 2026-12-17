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
    if len(verified) != len(set(verified)) or len(failed) != len(set(failed)):
        raise ValueError("worker receipts must not contain duplicate frames")
    if not set(verified).issubset(expected) or not set(failed).issubset(expected):
        raise ValueError("worker receipt contains an unexpected frame")
    if set(verified) & set(failed):
        raise ValueError("a frame cannot be both verified and failed")
    if max_retries < 0:
        raise ValueError("max_retries must be nonnegative")

    missing = [frame for frame in expected if frame not in set(verified)]
    retry = []
    terminal = []
    for frame in missing:
        attempts = retry_counts.get(frame, 0)
        if type(attempts) is not int or attempts < 0:
            raise ValueError("retry counts must be nonnegative integers")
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
