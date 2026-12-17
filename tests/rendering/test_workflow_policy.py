from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class WorkflowPolicyTests(unittest.TestCase):
    def test_production_workflow_is_manual_only_and_standard_runner_only(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        self.assertRegex(workflow, r"workflow_dispatch:")
        self.assertNotRegex(workflow, r"(?m)^\s*pull_request:")
        self.assertNotRegex(workflow, r"self-hosted|gpu-larger|ubuntu-latest")
        self.assertEqual(workflow.count("runs-on: ubuntu-24.04"), 3)
        self.assertRegex(workflow, r"max-parallel: 8")
        self.assertRegex(workflow, r"timeout-minutes: 330")
        self.assertIn("ANIMO_OUTPUT_AGE_IDENTITY", workflow)
        self.assertIn("assert_ciphertext_only", workflow)

    def test_production_artifacts_are_encrypted_and_short_lived(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        self.assertIn("scene.blend.age", workflow)
        self.assertIn("scene-manifest.json.age", workflow)
        self.assertIn("chunk-{worker}.tar.age", workflow)
        finalizer = (ROOT / "scripts/rendering/finalize.py").read_text(encoding="utf-8")
        self.assertIn('video_name = "preview.mp4" if profile == "preview" else "final.mp4"', finalizer)
        self.assertIn("full 1080p film production is blocked on GitHub-hosted Actions", finalizer)
        self.assertNotRegex(workflow, r"(?m)^\s*path:.*\.blend$")
        self.assertNotRegex(workflow, r"(?m)^\s*path:.*\.png$")
        self.assertGreaterEqual(workflow.count("retention-days: 1"), 3)

    def test_benchmark_full_preview_workload_has_only_a_narrow_one_shot_push_trigger(self):
        workflow = (ROOT / ".github/workflows/v002-render-benchmark.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("paths:\n      - '.github/workflows/v002-render-benchmark.yml'", workflow)
        self.assertNotIn("'scripts/rendering/**'", workflow)

    def test_benchmark_has_a_separate_clean_runner_reproduction(self):
        workflow = (ROOT / ".github/workflows/v002-render-benchmark.yml").read_text(encoding="utf-8")
        self.assertIn("clean-reproduction:", workflow)
        self.assertIn("reproduce_benchmark.py", workflow)
        self.assertIn("verify_sources.py", workflow)

    def test_blender_installer_uses_two_official_hosts_and_a_pinned_digest(self):
        installer = (ROOT / "scripts/rendering/install_blender.sh").read_text(encoding="utf-8")
        self.assertIn("https://mirror.blender.org/release/Blender5.2/", installer)
        self.assertIn("https://download.blender.org/release/Blender5.2/", installer)
        self.assertIn("6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204", installer)
        self.assertIn("Blender 5.2.5 LTS", installer)

    def test_all_render_workflows_use_the_verified_blender_installer(self):
        for name in ("v002-render-benchmark.yml", "v002-adaptive-render.yml"):
            workflow = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
            self.assertEqual(workflow.count("scripts/rendering/install_blender.sh"), 3)
            self.assertNotIn("download.blender.org/release/Blender5.2/", workflow)

    def test_adaptive_worker_byte_plan_uses_conservative_max_sample_size(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        self.assertIn("frame_size_samples = {frame: max_frame_bytes for frame in range(1, 145)}", workflow)
        self.assertIn("max_chunk_bytes=240 * 1024 * 1024", workflow)

    def test_preview_workflow_prepares_empty_chunk_directory_for_total_failure_recovery(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        self.assertIn("Prepare empty chunk directory for total-worker-failure recovery", workflow)
        self.assertIn('mkdir -p "$RUNNER_TEMP/chunks"', workflow)

    def test_benchmark_uses_real_frame_sizes_and_enforces_total_storage_budget(self):
        benchmark = (ROOT / "scripts/rendering/benchmark.py").read_text(encoding="utf-8")
        self.assertIn("frame_size_samples=conservative_frame_sizes", benchmark)
        self.assertIn("max_chunk_bytes=240 * 1024 * 1024", benchmark)
        self.assertIn("estimated_artifact_bytes = max_final_frame_bytes * 144", benchmark)
        self.assertIn("storage_budget_passed = estimated_artifact_bytes <= storage_budget_bytes", benchmark)
        self.assertIn("estimated_preview_artifact_bytes = max_preview_frame_bytes * 144", benchmark)
        self.assertIn("preview_storage_budget_passed", benchmark)

    def test_final_video_upload_precedes_intermediate_artifact_deletion(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        upload = workflow.index("Upload encrypted preview and sanitized report only")
        deletion = workflow.index("Delete encrypted scene and frame artifacts after verified finalization")
        self.assertLess(upload, deletion)
        self.assertRegex(workflow, r"assemble:[\s\S]*?permissions:\n      contents: read\n      actions: write")

    def test_github_actions_dispatch_is_preview_only_and_requires_owner_authorization(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        self.assertIn("options: [preview]", workflow)
        self.assertIn("owner_run_authorized:", workflow)
        self.assertIn("$" + "{{ inputs.owner_run_authorized }}", workflow)
        self.assertIn('if [[ "${PROFILE}" != "preview" ]]', workflow)
        self.assertIn("full 1080p film production is blocked", workflow)

    def test_production_dispatch_requires_owner_shared_storage_confirmation(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        self.assertIn("shared_storage_headroom_confirmed:", workflow)
        self.assertIn("type: boolean", workflow)
        self.assertIn("default: false", workflow)
        self.assertIn('if [[ "${SHARED_STORAGE_HEADROOM_CONFIRMED}" != "true" ]]', workflow)
        self.assertIn("Owner must confirm account-wide", workflow)

    def test_new_benchmark_candidate_cancels_stale_benchmark_run(self):
        workflow = (ROOT / ".github/workflows/v002-render-benchmark.yml").read_text(encoding="utf-8")
        self.assertIn("group: v20-v002-av0001-benchmark", workflow)
        self.assertIn("cancel-in-progress: true", workflow)

    def test_clean_runner_reproduction_is_labeled_perceptual_not_byte_exact(self):
        script = (ROOT / "scripts/rendering/reproduce_benchmark.py").read_text(encoding="utf-8")
        workflow = (ROOT / ".github/workflows/v002-render-benchmark.yml").read_text(encoding="utf-8")
        self.assertIn("compare perceptual fingerprints", script)
        self.assertIn("sample-frame perceptual fingerprints", workflow)
        self.assertIn("exact PNG hashes are retained as provenance", script)

    def test_synthetic_integration_injects_one_bounded_worker_failure(self):
        workflow = (ROOT / ".github/workflows/v002-render-integration.yml").read_text(encoding="utf-8")
        self.assertIn("simulate_failure", workflow)
        self.assertIn("--fail-after 3", workflow)
        self.assertIn("continue-on-error", workflow)
        self.assertIn("clean_runner_reproduction", (ROOT / "scripts/rendering/integration_assemble.py").read_text(encoding="utf-8"))


    def test_software_workflow_checks_the_complete_sha256_inventory(self):
        workflow = (ROOT / ".github/workflows/v002-render-software.yml").read_text(encoding="utf-8")
        self.assertIn("sha256sum --check SHA256SUMS.txt", workflow)

if __name__ == "__main__":
    unittest.main()
