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
) -> str:
    if profile not in {"preview", "final"} or engine not in {"CYCLES", "BLENDER_EEVEE_NEXT"}:
        raise ValueError("invalid render profile or engine")
    if type(samples) is not int or not 1 <= samples <= 256:
        raise ValueError("invalid sample count")
    if not isinstance(blender_version, str) or not blender_version.startswith("5.2.5"):
        raise ValueError("Blender version does not match the pinned runtime")
    resolution = [640, 360] if profile == "preview" else [1920, 1080]
    return fingerprint({
        "profile": profile,
        "resolution": resolution,
        "engine": engine,
        "samples": samples if engine == "CYCLES" else None,
        "device": "CPU" if engine == "CYCLES" else "SOFTWARE_OR_DRIVER",
        "frame_rate": 24,
        "frame_start": 1,
        "frame_end": 144,
        "image_format": "PNG",
        "color_mode": "RGB",
        "bit_depth": 8,
        "color_management": "Standard",
        "blender_version": blender_version,
        "blender_archive_sha256": BLENDER_ARCHIVE_SHA256,
        "render_script_sha256": file_sha256(ROOT / "scripts" / "rendering" / "render_chunk.py"),
        "png_decoder_script_sha256": file_sha256(ROOT / "scripts" / "g1" / "png_to_ppm.py"),
    })
