from __future__ import annotations

from pathlib import Path
from typing import Any

from scripts.rendering.render_job_contract import fingerprint

ROOT = Path(__file__).resolve().parents[2]
BLENDER_ARCHIVE_SHA256 = "6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204"


def file_sha256(path: Path) -> str:
    import hashlib
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_scene_fingerprint(scene_manifest: dict[str, Any]) -> str:
    scene_spec = scene_manifest.get("scene_spec_fingerprint_sha256")
    scene_sha = scene_manifest.get("scene_sha256")
    if not isinstance(scene_spec, str) or len(scene_spec) != 64 or not isinstance(scene_sha, str) or len(scene_sha) != 64:
        raise ValueError("scene manifest lacks exact source and binary fingerprints")
    return fingerprint({
        "scene_spec_fingerprint_sha256": scene_spec,
        "scene_sha256": scene_sha,
    })


def build_settings_fingerprint(
    profile: str,
    engine: str,
    samples: int,
    blender_version: str,
    denoising: bool | None = None,
) -> str:
    if profile not in {"preview", "final"} or engine not in {"CYCLES", "BLENDER_EEVEE_NEXT"}:
        raise ValueError("invalid render profile or engine")
    if type(samples) is not int or not 1 <= samples <= 256:
        raise ValueError("invalid sample count")
    if not isinstance(blender_version, str) or not blender_version.startswith("5.2.5"):
        raise ValueError("Blender version does not match the pinned runtime")
    if denoising is not None and type(denoising) is not bool:
        raise ValueError("invalid denoising setting")
    selected_denoising = (profile == "final") if denoising is None else denoising
    resolution = [640, 360] if profile == "preview" else [1920, 1080]
    return fingerprint({
        "profile": profile,
        "resolution": resolution,
        "engine": engine,
        "samples": samples if engine == "CYCLES" else None,
        "device": "CPU" if engine == "CYCLES" else "SOFTWARE_OR_DRIVER",
        "cycles_seed": 41 if engine == "CYCLES" else None,
        "denoising": selected_denoising if engine == "CYCLES" else None,
        "adaptive_sampling": False if engine == "CYCLES" else None,
        "threads_mode": "AUTO",
        "film_transparent": False,
        "frame_rate": 24,
        "fps_base": 1.0,
        "frame_start": 1,
        "frame_end": 144,
        "image_format": "PNG",
        "color_mode": "RGB",
        "bit_depth": 8,
        "color_management": "Standard",
        "png_compression": 100,
        "blender_version": blender_version,
        "blender_archive_sha256": BLENDER_ARCHIVE_SHA256,
        "render_script_sha256": file_sha256(ROOT / "scripts" / "rendering" / "render_chunk.py"),
        "png_decoder_script_sha256": file_sha256(ROOT / "scripts" / "g1" / "png_to_ppm.py"),
    })

def perceptual_hash_png(path: Path) -> str:
    import math
    import statistics
    from scripts.g1.png_to_ppm import decode_png_rgb8

    width, height, rgb = decode_png_rgb8(Path(path).read_bytes())
    side = 32
    sums = [0] * (side * side)
    counts = [0] * (side * side)
    for y in range(height):
        gy = min(side - 1, y * side // height)
        row_offset = y * width * 3
        for x in range(width):
            gx = min(side - 1, x * side // width)
            offset = row_offset + x * 3
            luminance = 299 * rgb[offset] + 587 * rgb[offset + 1] + 114 * rgb[offset + 2]
            index = gy * side + gx
            sums[index] += luminance
            counts[index] += 1
    small = [
        [sums[y * side + x] / max(1, counts[y * side + x]) for x in range(side)]
        for y in range(side)
    ]
    cosine = [
        [math.cos(((2 * position + 1) * frequency * math.pi) / (2 * side)) for position in range(side)]
        for frequency in range(8)
    ]
    coefficients = []
    for vertical in range(8):
        for horizontal in range(8):
            value = 0.0
            for y in range(side):
                cy = cosine[vertical][y]
                row = small[y]
                for x in range(side):
                    value += row[x] * cosine[horizontal][x] * cy
            coefficients.append(value)
    median = statistics.median(coefficients[1:])
    bits = 0
    for index, coefficient in enumerate(coefficients[1:]):
        if coefficient >= median:
            bits |= 1 << index
    return f"{bits:016x}"


def compare_perceptual_hash_maps(
    expected: dict[str, str],
    actual: dict[str, str],
    *,
    max_hamming_distance: int = 8,
) -> dict:
    if type(max_hamming_distance) is not int or not 0 <= max_hamming_distance <= 63:
        raise ValueError("perceptual hash tolerance must be between 0 and 63")
    expected_keys = set(expected)
    actual_keys = set(actual)
    missing = sorted(expected_keys - actual_keys, key=int)
    unexpected = sorted(actual_keys - expected_keys, key=int)
    distances = {}
    for key in expected_keys & actual_keys:
        left, right = expected[key], actual[key]
        if not isinstance(left, str) or not isinstance(right, str) or len(left) != 16 or len(right) != 16:
            raise ValueError("perceptual frame hashes must be 64-bit hexadecimal strings")
        try:
            distance = (int(left, 16) ^ int(right, 16)).bit_count()
        except ValueError as exc:
            raise ValueError("perceptual frame hash is not hexadecimal") from exc
        distances[key] = distance
    mismatched = sorted((key for key, distance in distances.items() if distance > max_hamming_distance), key=int)
    return {
        "passed": not missing and not unexpected and not mismatched,
        "expected_frame_count": len(expected),
        "actual_frame_count": len(actual),
        "missing_frames": missing,
        "unexpected_frames": unexpected,
        "mismatched_frames": mismatched,
        "max_hamming_distance": max(distances.values(), default=0),
        "allowed_hamming_distance": max_hamming_distance,
        "frame_distances": {key: distances[key] for key in sorted(distances, key=int)},
    }
