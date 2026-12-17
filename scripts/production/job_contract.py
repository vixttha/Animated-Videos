#!/usr/bin/env python3
"""Validate and plan V20 production jobs without executing creative work.

This module deliberately has no Blender, FFmpeg, network, provider, or third-party
runtime dependency. Planning is deterministic and read-only; dispatch is disabled.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_JOB = ROOT / "production" / "jobs" / "AV-0001-the-seedkeeper.json"
SCHEMA_VERSION = "1.0.0"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

EXPECTED_SPECIFICATIONS = {
    "creative_spec": ("docs/CREATIVE-SPEC.md", "92ef96b83a7b04a26cb38c8de6366366f040c3a7"),
    "asset_specifications": ("docs/ASSET-SPECIFICATIONS.md", "2f2c2a532916f04e63b6cfebd2d8ec175030aec4"),
    "storyboard": ("docs/STORYBOARD.md", "3b3e75463ea7d487141386785ea463a6c37c0dc7"),
    "animation_breakdown": ("docs/ANIMATION-BREAKDOWN.md", "5fcb966ad85dc5b87bb7e5db777563d1e5ff2127"),
    "rights_register": ("docs/RIGHTS-REGISTER.md", "e6b6c6764c9ee155dbde08583ccb6d096e4d8e5a"),
    "film_record": ("records/film.json", "4abacd25daf6757c5811b01b14ad93b6fb3e4620"),
    "production_acceptance": ("docs/PRODUCTION-AND-ACCEPTANCE.md", "b7b3fd13941e12b2955019b39bbf6b9b444e51a8"),
}
EXPECTED_BEATS = (
    ("establish", 1, 24),
    ("discovery", 25, 48),
    ("decision", 49, 72),
    ("illumination", 73, 96),
    ("resolution", 97, 120),
    ("hold", 121, 144),
)
EXPECTED_PROFILES = {
    "preview": {"id": "preview-640x360-24fps", "width": 640, "height": 360},
    "final": {"id": "final-target-1920x1080-24fps", "width": 1920, "height": 1080},
}


class ContractError(ValueError):
    """Raised when a production contract or inventory is unsafe or inconsistent."""


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def _keys(value: Any, expected: set[str], label: str) -> None:
    _expect(type(value) is dict, f"{label} must be an object")
    actual = set(value)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    _expect(not missing, f"{label} missing keys: {', '.join(missing)}")
    _expect(not extra, f"{label} has unknown keys: {', '.join(extra)}")


def _text(value: Any, label: str) -> None:
    _expect(type(value) is str and bool(value.strip()), f"{label} must be a non-empty string")


def _integer(value: Any, label: str) -> None:
    _expect(type(value) is int, f"{label} must be an integer")


def _sha1(value: Any, label: str) -> None:
    _expect(type(value) is str and HEX40.fullmatch(value) is not None, f"{label} must be a lowercase 40-character SHA-1")


def _sha256(value: Any, label: str) -> None:
    _expect(type(value) is str and HEX64.fullmatch(value) is not None, f"{label} must be a lowercase 64-character SHA-256")


def _safe_relative_path(value: Any, label: str) -> None:
    _text(value, label)
    path = Path(value)
    _expect(not path.is_absolute(), f"{label} must be relative")
    _expect(".." not in path.parts and "\\" not in value, f"{label} contains an unsafe path segment")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ContractError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def load_json(path: str | Path) -> Any:
    source = Path(path)
    try:
        return json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    except OSError as exc:
        raise ContractError(f"cannot read {source}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ContractError(f"invalid JSON in {source}: {exc.msg} at line {exc.lineno} column {exc.colno}") from exc


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def fingerprint(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def validate_job(job: Any) -> None:
    top = {"schema_version", "job_id", "milestone", "mode", "film", "timeline", "profiles", "storyboard", "dependencies", "rights", "execution", "output"}
    _keys(job, top, "job")
    _expect(job["schema_version"] == SCHEMA_VERSION, "unsupported schema_version")
    _expect(job["job_id"] == "AV-0001-v0.0.0.1", "job_id does not match the authorized AV-0001 milestone")
    _expect(job["milestone"] == "v0.0.0.1", "milestone must be v0.0.0.1")
    _expect(job["mode"] == "dry_run_only", "only dry_run_only mode is permitted")

    film = job["film"]
    _keys(film, {"id", "title", "source_branch", "source_commit", "status", "specifications"}, "film")
    _expect(film["id"] == "AV-0001" and film["title"] == "The Seedkeeper", "film identity mismatch")
    _expect(film["source_branch"] == "film/AV-0001-the-seedkeeper", "film source branch mismatch")
    _sha1(film["source_commit"], "film.source_commit")
    _expect(film["source_commit"] == "5589a6a6e19e3818b6782d1f1538c43ff6eacaa7", "film source commit is not the reconciled specification snapshot")
    _expect(film["status"] == "preproduction_specification_complete", "film must remain at the preproduction-specification stage")
    _keys(film["specifications"], set(EXPECTED_SPECIFICATIONS), "film.specifications")
    for name, (expected_path, expected_sha) in EXPECTED_SPECIFICATIONS.items():
        ref = film["specifications"][name]
        _keys(ref, {"path", "blob_sha"}, f"film.specifications.{name}")
        _safe_relative_path(ref["path"], f"film.specifications.{name}.path")
        _sha1(ref["blob_sha"], f"film.specifications.{name}.blob_sha")
        _expect((ref["path"], ref["blob_sha"]) == (expected_path, expected_sha), f"film specification pin mismatch: {name}")

    timeline = job["timeline"]
    _keys(timeline, {"frame_rate", "frame_start", "frame_end", "frame_count", "duration_seconds", "aspect_ratio", "shot_count", "audio_required"}, "timeline")
    for key in ("frame_rate", "frame_start", "frame_end", "frame_count", "duration_seconds", "shot_count"):
        _integer(timeline[key], f"timeline.{key}")
    _expect(timeline["frame_rate"] == 24, "timeline frame_rate must be 24")
    _expect(timeline["frame_start"] == 1 and timeline["frame_end"] == 144, "timeline must cover frames 1–144")
    _expect(timeline["frame_count"] == timeline["frame_end"] - timeline["frame_start"] + 1, "timeline frame_count does not match its inclusive range")
    _expect(timeline["frame_count"] == 144, "timeline must contain exactly 144 frames")
    _expect(timeline["duration_seconds"] == 6, "timeline duration must be six seconds")
    _expect(timeline["duration_seconds"] * timeline["frame_rate"] == timeline["frame_count"], "timeline duration and frame rate are inconsistent")
    _expect(timeline["aspect_ratio"] == "16:9" and timeline["shot_count"] == 1, "timeline must remain one 16:9 shot")
    _expect(timeline["audio_required"] is False, "AV-0001 does not require audio")

    profiles = job["profiles"]
    _keys(profiles, {"preview", "final"}, "profiles")
    for profile_name, expected in EXPECTED_PROFILES.items():
        profile = profiles[profile_name]
        _keys(profile, {"id", "width", "height", "frame_rate", "frame_start", "frame_end", "aspect_ratio", "image_format", "color_mode", "bit_depth"}, f"profiles.{profile_name}")
        _expect(profile["id"] == expected["id"], f"profiles.{profile_name}.id mismatch")
        for numeric_key in ("width", "height", "frame_rate", "frame_start", "frame_end", "bit_depth"):
            _integer(profile[numeric_key], f"profiles.{profile_name}.{numeric_key}")
        _expect((profile["width"], profile["height"]) == (expected["width"], expected["height"]), f"profiles.{profile_name} resolution mismatch")
        _expect(profile["width"] * 9 == profile["height"] * 16, f"profiles.{profile_name} is not 16:9")
        _expect(profile["frame_rate"] == timeline["frame_rate"], f"profiles.{profile_name} frame rate mismatch")
        _expect((profile["frame_start"], profile["frame_end"]) == (timeline["frame_start"], timeline["frame_end"]), f"profiles.{profile_name} frame range mismatch")
        _expect(profile["aspect_ratio"] == timeline["aspect_ratio"], f"profiles.{profile_name} aspect ratio mismatch")
        _expect(profile["image_format"] == "PNG" and profile["color_mode"] == "RGB" and profile["bit_depth"] == 8, f"profiles.{profile_name} must be PNG RGB8")

    storyboard = job["storyboard"]
    _expect(type(storyboard) is list and len(storyboard) == len(EXPECTED_BEATS), "storyboard must contain exactly six beats")
    next_frame = timeline["frame_start"]
    for index, (beat, expected) in enumerate(zip(storyboard, EXPECTED_BEATS), start=1):
        _keys(beat, {"beat", "frame_start", "frame_end", "acceptance_focus"}, f"storyboard[{index}]")
        _text(beat["acceptance_focus"], f"storyboard[{index}].acceptance_focus")
        _expect((beat["beat"], beat["frame_start"], beat["frame_end"]) == expected, f"storyboard beat {index} does not match the approved six-beat sequence")
        _expect(beat["frame_start"] == next_frame, f"storyboard beat {index} leaves a gap or overlap")
        _integer(beat["frame_start"], f"storyboard[{index}].frame_start")
        _integer(beat["frame_end"], f"storyboard[{index}].frame_end")
        _expect(beat["frame_end"] >= beat["frame_start"], f"storyboard beat {index} has a reversed range")
        next_frame = beat["frame_end"] + 1
    _expect(next_frame == timeline["frame_end"] + 1, "storyboard does not cover the complete timeline")

    deps = job["dependencies"]
    _keys(deps, {"production_pipeline_baseline", "g1_accepted_candidate", "bart_consumer_commit", "bart_upstream_commit", "blender", "ffmpeg"}, "dependencies")
    for key in ("production_pipeline_baseline", "g1_accepted_candidate", "bart_consumer_commit", "bart_upstream_commit"):
        _sha1(deps[key], f"dependencies.{key}")
    _expect(deps["production_pipeline_baseline"] == "da19852e3ad857a4b4afba51dfa6f6a2d7e4156f", "production pipeline baseline mismatch")
    _expect(deps["g1_accepted_candidate"] == "58a095633ae99b013c0e81da4207cf5c0a35278c", "accepted G1 candidate mismatch")
    _expect(deps["bart_consumer_commit"] == "fae54ebc84eddf921277b92e5afb9b2305bc9f41", "BART consumer pin mismatch")
    _expect(deps["bart_upstream_commit"] == "e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb", "BART upstream pin mismatch")
    _keys(deps["blender"], {"version", "archive_sha256"}, "dependencies.blender")
    _expect(deps["blender"]["version"] == "5.2.5", "Blender version pin mismatch")
    _sha256(deps["blender"]["archive_sha256"], "dependencies.blender.archive_sha256")
    _expect(deps["blender"]["archive_sha256"] == "6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204", "Blender archive checksum mismatch")
    _keys(deps["ffmpeg"], {"version", "license", "external_libraries_enabled"}, "dependencies.ffmpeg")
    _expect(deps["ffmpeg"]["version"] == "9.1" and deps["ffmpeg"]["license"] == "LGPL-2.1-or-later", "FFmpeg pin/license mismatch")
    _expect(deps["ffmpeg"]["external_libraries_enabled"] is False, "external FFmpeg libraries are prohibited")

    rights = job["rights"]
    _keys(rights, {"original_assets_only", "external_creative_assets", "creative_materials_license", "public_repository_creative_assets_allowed", "av_law_001"}, "rights")
    _expect(rights["original_assets_only"] is True, "only original creative assets are permitted in this job")
    _expect(rights["external_creative_assets"] == "prohibited_without_verified_rights_and_recorded_approval", "external creative asset rights gate mismatch")
    _expect(rights["creative_materials_license"] == "reserved_all_rights_no_license_granted", "creative rights must remain reserved")
    _expect(rights["public_repository_creative_assets_allowed"] is False, "creative assets must not be written to the public repository")
    _expect(rights["av_law_001"] == "unresolved", "AV-LAW-001 must remain unresolved")

    execution = job["execution"]
    _keys(execution, {"mode", "creative_render_authorized", "authorized_worker", "github_actions_creative_rendering_allowed", "dispatch_allowed", "status", "reason"}, "execution")
    _expect(execution["mode"] == "dry_run_only", "execution mode must remain dry-run only")
    for key in ("creative_render_authorized", "authorized_worker", "github_actions_creative_rendering_allowed", "dispatch_allowed"):
        _expect(execution[key] is False, f"execution.{key} must be false (fail-closed)")
    _expect(execution["status"] == "blocked" and execution["reason"] == "no_compliant_route_under_current_constraints", "execution blocker must remain explicit")

    output = job["output"]
    _keys(output, {"native_frames_authoritative", "container_candidate", "codec", "audio_required"}, "output")
    _expect(output["native_frames_authoritative"] is True, "native image frames must remain the source of truth")
    _expect(output["container_candidate"] == "MP4", "MP4 remains a candidate container")
    _expect(output["codec"] == "not_selected_pending_authorized_benchmark", "final codec must remain undecided")
    _expect(output["audio_required"] is False, "audio must not become a requirement")


def validate_inventory(inventory: Any, job: dict[str, Any], profile_name: str) -> dict[int, dict[str, Any]]:
    _keys(inventory, {"schema_version", "profile_id", "frames"}, "inventory")
    _expect(inventory["schema_version"] == SCHEMA_VERSION, "unsupported inventory schema_version")
    _expect(profile_name in job["profiles"], "unknown profile for inventory")
    _expect(inventory["profile_id"] == job["profiles"][profile_name]["id"], "inventory profile_id does not match selected profile")
    _expect(type(inventory["frames"]) is list, "inventory.frames must be an array")
    start, end = job["timeline"]["frame_start"], job["timeline"]["frame_end"]
    by_frame: dict[int, dict[str, Any]] = {}
    for index, record in enumerate(inventory["frames"]):
        label = f"inventory.frames[{index}]"
        _expect(type(record) is dict, f"{label} must be an object")
        actual_keys = set(record)
        _expect({"frame", "valid"}.issubset(actual_keys), f"{label} is missing required keys")
        _expect(actual_keys.issubset({"frame", "valid", "sha256"}), f"{label} has unknown keys")
        _integer(record["frame"], f"{label}.frame")
        _expect(start <= record["frame"] <= end, f"inventory frame outside authorized range: {record['frame']}")
        _expect(type(record["valid"]) is bool, f"{label}.valid must be boolean")
        if "sha256" in record:
            _sha256(record["sha256"], f"{label}.sha256")
        if record["valid"]:
            _expect("sha256" in record, f"valid inventory frame {record['frame']} requires sha256")
        _expect(record["frame"] not in by_frame, f"duplicate inventory frame: {record['frame']}")
        by_frame[record["frame"]] = record
    return by_frame


def build_profile_plan(job: dict[str, Any], profile_name: str, inventory: Any | None = None) -> dict[str, Any]:
    profile = job["profiles"][profile_name]
    observed = validate_inventory(inventory, job, profile_name) if inventory is not None else {}
    retained: list[int] = []
    missing: list[int] = []
    invalid: list[int] = []
    tasks: list[dict[str, Any]] = []
    for frame in range(job["timeline"]["frame_start"], job["timeline"]["frame_end"] + 1):
        record = observed.get(frame)
        if inventory is None:
            state, action = "unassessed", "await_inventory"
        elif record is None:
            state, action = "missing", "render_when_authorized"
            missing.append(frame)
        elif record["valid"]:
            state, action = "valid", "retain"
            retained.append(frame)
        else:
            state, action = "invalid", "regenerate_when_authorized"
            invalid.append(frame)
        tasks.append({"frame": frame, "state": state, "action": action})
    return {
        "profile": profile,
        "frame_count": job["timeline"]["frame_count"],
        "frame_range": [job["timeline"]["frame_start"], job["timeline"]["frame_end"]],
        "frame_tasks": tasks,
        "recovery": {
            "inventory_supplied": inventory is not None,
            "present_frames": len(observed),
            "retained_frames": retained,
            "missing_frames": missing,
            "invalid_frames": invalid,
            "frames_to_regenerate": sorted(missing + invalid),
        },
    }


def build_plan(job: dict[str, Any], profile_name: str = "both", inventory: Any | None = None) -> dict[str, Any]:
    validate_job(job)
    _expect(profile_name in {"preview", "final", "both"}, "profile must be preview, final, or both")
    _expect(not (profile_name == "both" and inventory is not None), "select one profile when supplying a frame inventory")
    names = ("preview", "final") if profile_name == "both" else (profile_name,)
    return {
        "plan_schema_version": SCHEMA_VERSION,
        "job_id": job["job_id"],
        "job_fingerprint_sha256": fingerprint(job),
        "mode": "dry_run_plan",
        "plans": [build_profile_plan(job, name, inventory) for name in names],
        "execution_gate": {
            "status": "blocked",
            "dispatch_allowed": False,
            "reason": job["execution"]["reason"],
            "render_commands_emitted": False,
            "creative_compute_started": False,
        },
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate and plan a V20 production job without rendering.")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="validate a production job manifest")
    validate.add_argument("job", nargs="?", default=str(DEFAULT_JOB), help="job JSON path")
    plan = sub.add_parser("plan", help="create a deterministic dry-run frame plan")
    plan.add_argument("job", nargs="?", default=str(DEFAULT_JOB), help="job JSON path")
    plan.add_argument("--profile", choices=("preview", "final", "both"), default="both")
    plan.add_argument("--inventory", help="optional read-only frame inventory JSON for one selected profile")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        job = load_json(args.job)
        validate_job(job)
        if args.command == "validate":
            result = {
                "valid": True,
                "job_id": job["job_id"],
                "job_fingerprint_sha256": fingerprint(job),
                "frame_count": job["timeline"]["frame_count"],
                "execution_dispatch_allowed": False,
            }
        else:
            inventory = load_json(args.inventory) if args.inventory else None
            result = build_plan(job, args.profile, inventory)
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0
    except (ContractError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
