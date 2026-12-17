from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_JOB = ROOT / "production" / "jobs" / "AV-0001-render-v002.json"
EXPECTED_PIPELINE_BASELINE = "631e2fb598fdab289948871a27a2e00594ac9256"
EXPECTED_G1 = "58a095633ae99b013c0e81da4207cf5c0a35278c"
EXPECTED_FILM_COMMIT = "5589a6a6e19e3818b6782d1f1538c43ff6eacaa7"
EXPECTED_SOURCE_DOCUMENTS = {
    "README.md": "bf439952242c7401311078c0d5e217cbc43fd2ea",
    "docs/CREATIVE-SPEC.md": "92ef96b83a7b04a26cb38c8de6366366f040c3a7",
    "docs/ASSET-SPECIFICATIONS.md": "2f2c2a532916f04e63b6cfebd2d8ec175030aec4",
    "docs/STORYBOARD.md": "3b3e75463ea7d487141386785ea463a6c37c0dc7",
    "docs/ANIMATION-BREAKDOWN.md": "5fcb966ad85dc5b87bb7e5db777563d1e5ff2127",
    "docs/SCENE-AND-CAMERA-SPEC.md": "263c0552f907d868b63b0d7f9df9d24297cb51f6",
    "docs/PRODUCTION-AND-ACCEPTANCE.md": "b7b3fd13941e12b2955019b39bbf6b9b444e51a8",
    "docs/RIGHTS-REGISTER.md": "e6b6c6764c9ee155dbde08583ccb6d096e4d8e5a",
    "records/film.json": "4abacd25daf6757c5811b01b14ad93b6fb3e4620",
}


class ContractError(ValueError):
    """Raised when a production render contract is invalid."""


def _pairs_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_pairs_no_duplicates)
    except (OSError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot load JSON: {exc}") from exc
    if type(value) is not dict:
        raise ContractError("render job must be a JSON object")
    return value


def fingerprint(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def _keys(value: dict, expected: set[str], label: str) -> None:
    _require(type(value) is dict, f"{label} must be an object")
    actual = set(value)
    _require(actual == expected, f"{label} keys mismatch; missing={sorted(expected - actual)}, unknown={sorted(actual - expected)}")


def _sha(value: Any, label: str, length: int = 40) -> None:
    _require(type(value) is str and len(value) == length and all(c in "0123456789abcdef" for c in value), f"{label} must be lowercase SHA-{length * 4}")


def load_job(path: Path = DEFAULT_JOB) -> dict[str, Any]:
    """Load the immutable versioned render-job manifest without mutating it."""
    return load_json(path)


def validate_job(job: dict[str, Any]) -> dict[str, Any]:
    expected_top = {
        "schema_version", "job_id", "film", "timeline", "profiles", "dependencies",
        "runner_policy", "authority", "security", "rights", "execution",
    }
    _keys(job, expected_top, "job")
    _require(job["schema_version"] == "2.0.0", "unsupported render job schema_version")
    _require(job["job_id"] == "AV-0001-v0.0.0.2", "job_id mismatch")

    film = job["film"]
    _keys(film, {"film_id", "title", "source_branch", "source_commit", "source_documents"}, "film")
    _require(film["film_id"] == "AV-0001" and film["title"] == "The Seedkeeper", "film identity mismatch")
    _require(film["source_branch"] == "film/AV-0001-the-seedkeeper", "film source branch mismatch")
    _require(film["source_commit"] == EXPECTED_FILM_COMMIT, "film source commit mismatch")
    documents = film["source_documents"]
    _require(type(documents) is list and len(documents) == 9, "film must pin all nine canonical source documents")
    observed = {}
    for index, item in enumerate(documents):
        _keys(item, {"path", "blob_sha"}, f"film.source_documents[{index}]")
        _require(item["path"] not in observed, "duplicate canonical film source document")
        _sha(item["blob_sha"], f"film.source_documents[{index}].blob_sha")
        observed[item["path"]] = item["blob_sha"]
    _require(observed == EXPECTED_SOURCE_DOCUMENTS, "canonical film source pins do not match the verified AV-0001 specification snapshot")

    timeline = job["timeline"]
    _keys(timeline, {"frame_start", "frame_end", "frame_count", "frame_rate", "duration_seconds", "aspect_ratio", "shot_count", "audio_required"}, "timeline")
    _require((timeline["frame_start"], timeline["frame_end"], timeline["frame_count"]) == (1, 144, 144), "timeline must cover exactly frames 1–144")
    _require(timeline["frame_rate"] == 24 and timeline["duration_seconds"] == 6, "timeline must be six seconds at 24 FPS")
    _require(timeline["frame_rate"] * timeline["duration_seconds"] == timeline["frame_count"], "timeline duration/frame count mismatch")
    _require(timeline["aspect_ratio"] == "16:9" and timeline["shot_count"] == 1, "AV-0001 must remain one 16:9 shot")
    _require(timeline["audio_required"] is False, "AV-0001 must remain silent")

    profiles = job["profiles"]
    _keys(profiles, {"preview", "final"}, "profiles")
    for name, size in (("preview", [640, 360]), ("final", [1920, 1080])):
        profile = profiles[name]
        _keys(profile, {"id", "resolution", "frame_rate", "frame_start", "frame_end", "image_format", "color_mode", "bit_depth"}, f"profiles.{name}")
        _require(profile["resolution"] == size, f"{name} profile resolution mismatch")
        _require(profile["frame_rate"] == 24 and profile["frame_start"] == 1 and profile["frame_end"] == 144, f"{name} profile timeline mismatch")
        _require(profile["image_format"] == "PNG" and profile["color_mode"] == "RGB" and profile["bit_depth"] == 8, f"{name} profile must be PNG RGB8")

    deps = job["dependencies"]
    _keys(deps, {"production_pipeline_baseline", "g1_accepted_candidate", "bart_commit", "blender", "ffmpeg", "age"}, "dependencies")
    _sha(deps["production_pipeline_baseline"], "dependencies.production_pipeline_baseline")
    _sha(deps["g1_accepted_candidate"], "dependencies.g1_accepted_candidate")
    _sha(deps["bart_commit"], "dependencies.bart_commit")
    _require(deps["production_pipeline_baseline"] == EXPECTED_PIPELINE_BASELINE, "production pipeline baseline mismatch")
    _require(deps["g1_accepted_candidate"] == EXPECTED_G1, "G1 accepted candidate mismatch")
    _require(deps["bart_commit"] == "fae54ebc84eddf921277b92e5afb9b2305bc9f41", "BART pin mismatch")
    _keys(deps["blender"], {"version", "archive_sha256"}, "dependencies.blender")
    _require(deps["blender"]["version"] == "5.2.5", "Blender version mismatch")
    _sha(deps["blender"]["archive_sha256"], "dependencies.blender.archive_sha256", 64)
    _keys(deps["ffmpeg"], {"version", "license", "external_libraries_enabled"}, "dependencies.ffmpeg")
    _require(deps["ffmpeg"] == {"version": "9.1", "license": "LGPL-2.1-or-later", "external_libraries_enabled": False}, "FFmpeg license/build boundary mismatch")
    _keys(deps["age"], {"version", "archive_sha256", "license"}, "dependencies.age")
    _require(deps["age"]["version"] == "1.4.0" and deps["age"]["license"] == "BSD-3-Clause", "age version/license mismatch")
    _sha(deps["age"]["archive_sha256"], "dependencies.age.archive_sha256", 64)

    policy = job["runner_policy"]
    _keys(policy, {"provider", "runner", "public_repository_required", "cost_usd", "gpu_required", "max_matrix_workers", "github_free_concurrency_ceiling", "job_timeout_seconds", "max_job_timeout_seconds"}, "runner_policy")
    _require(policy["provider"] == "github_actions" and policy["runner"] == "ubuntu-24.04", "only standard public GitHub-hosted runners are permitted")
    _require(policy["public_repository_required"] is True, "free standard runner workflow requires a public repository")
    _require(policy["cost_usd"] == 0, "project must remain zero-cost")
    _require(policy["gpu_required"] is False, "GPU/larger runners are prohibited")
    _require(policy["max_matrix_workers"] <= 8 and policy["max_matrix_workers"] >= 1, "matrix worker ceiling must be between 1 and 8")
    _require(policy["github_free_concurrency_ceiling"] == 20 and policy["max_matrix_workers"] <= policy["github_free_concurrency_ceiling"], "GitHub Free concurrency ceiling mismatch")
    _require(policy["job_timeout_seconds"] <= 19800 and policy["job_timeout_seconds"] < policy["max_job_timeout_seconds"] == 21600, "job timeout must remain below six hours")

    authority = job["authority"]
    _keys(authority, {"workload_scope", "software_project_associated", "third_party_customer_workloads", "general_purpose_render_service", "disproportionate_use_controls", "github_terms_reviewed"}, "authority")
    _require(authority["workload_scope"] == "first_party_animolume_studio_project", "workload must remain first-party")
    _require(authority["software_project_associated"] is True, "Actions workload must be associated with this software project")
    _require(authority["third_party_customer_workloads"] is False, "third-party workloads are prohibited")
    _require(authority["general_purpose_render_service"] is False, "general-purpose render service is prohibited")
    _require(authority["disproportionate_use_controls"] is True, "excessive-use controls are required")
    _require(authority["github_terms_reviewed"] is True, "GitHub Additional Product Terms must be acknowledged")

    security = job["security"]
    _keys(security, {"creative_outputs_public", "plaintext_creative_artifacts_allowed", "encrypted_artifacts_required", "encryption_tool", "required_identity_secret", "fail_closed_without_identity", "sanitized_reports_allowed"}, "security")
    _require(security["creative_outputs_public"] is False, "creative outputs must not be public")
    _require(security["plaintext_creative_artifacts_allowed"] is False, "plaintext creative artifacts are prohibited")
    _require(security["encrypted_artifacts_required"] is True and security["encryption_tool"] == "age", "age encryption is mandatory")
    _require(security["required_identity_secret"] == "ANIMO_OUTPUT_AGE_IDENTITY", "owner identity secret name mismatch")
    _require(security["fail_closed_without_identity"] is True, "production must fail closed without the owner identity")
    _require(security["sanitized_reports_allowed"] is True, "sanitized benchmark/verification receipts may be uploaded")

    rights = job["rights"]
    _keys(rights, {"original_assets_only", "external_creative_assets", "creative_materials_license", "av_law_001", "audio_required"}, "rights")
    _require(rights["original_assets_only"] is True, "only original creative assets are permitted")
    _require(rights["external_creative_assets"] == "prohibited_without_verified_rights_and_recorded_approval", "external asset rights gate mismatch")
    _require(rights["creative_materials_license"] == "reserved_all_rights_no_license_granted", "creative rights boundary mismatch")
    _require(rights["av_law_001"] == "unresolved", "AV-LAW-001 must remain unresolved")
    _require(rights["audio_required"] is False, "audio is not required")

    execution = job["execution"]
    _keys(execution, {
        "mode", "preview_acceptance_dispatch", "production_dispatch",
        "automatic_push_render", "dispatch_requires_owner_authorization",
        "dispatch_requires_owner_identity", "final_profile_benchmark_samples_only",
        "full_1080p_film_production_on_github_actions", "main_merge_allowed",
        "public_release_allowed",
    }, "execution")
    _require(execution["mode"] == "workflow_dispatch_only", "preview acceptance must be explicitly dispatched")
    _require(execution["preview_acceptance_dispatch"] is True, "only the owner-authorized preview acceptance workflow may dispatch")
    _require(execution["production_dispatch"] is False, "full film production dispatch is not authorized")
    _require(execution["automatic_push_render"] is False, "rendering must not start on arbitrary pushes")
    _require(execution["dispatch_requires_owner_authorization"] is True, "preview dispatch must require explicit owner authorization")
    _require(execution["dispatch_requires_owner_identity"] is True, "encrypted preview dispatch must require the owner identity")
    _require(execution["final_profile_benchmark_samples_only"] is True, "the final profile may be used only for bounded software benchmark samples")
    _require(execution["full_1080p_film_production_on_github_actions"] is False, "full 1080p film production is blocked on GitHub-hosted Actions")
    _require(execution["main_merge_allowed"] is False and execution["public_release_allowed"] is False, "merge/release are outside scope")

    return {
        "valid": True,
        "job_id": job["job_id"],
        "job_fingerprint": fingerprint(job),
        "film_id": film["film_id"],
        "timeline": timeline,
        "profiles": profiles,
        "runner_policy": policy,
        "authority": authority,
        "security": security,
    }


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Validate the V20 v0.0.0.2 rendering job.")
    parser.add_argument("job", nargs="?", type=Path, default=DEFAULT_JOB)
    args = parser.parse_args()
    try:
        result = validate_job(load_json(args.job))
    except (ContractError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
