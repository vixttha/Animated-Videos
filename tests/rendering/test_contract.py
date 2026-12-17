from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering import render_job_contract as contract


class RenderJobContractTests(unittest.TestCase):
    def setUp(self):
        self.job = contract.load_job(contract.DEFAULT_JOB)

    def test_owner_manifest_validates_as_first_party_project_work(self):
        result = contract.validate_job(self.job)
        self.assertTrue(result["valid"])
        self.assertEqual(result["job_id"], "AV-0001-v0.0.0.2")
        self.assertEqual(result["authority"]["workload_scope"], "first_party_animolume_studio_project")

    def test_standard_public_runner_policy_is_free_and_bounded(self):
        result = contract.validate_job(self.job)
        policy = result["runner_policy"]
        self.assertEqual(policy["runner"], "ubuntu-24.04")
        self.assertEqual(policy["max_matrix_workers"], 8)
        self.assertLessEqual(policy["max_matrix_workers"], policy["github_free_concurrency_ceiling"])
        self.assertFalse(policy["gpu_required"])
        self.assertEqual(policy["cost_usd"], 0)

    def test_rejects_general_purpose_render_service(self):
        changed = copy.deepcopy(self.job)
        changed["authority"]["workload_scope"] = "general_render_service"
        with self.assertRaisesRegex(contract.ContractError, "first-party"):
            contract.validate_job(changed)

    def test_rejects_third_party_customer_workload(self):
        changed = copy.deepcopy(self.job)
        changed["authority"]["third_party_customer_workloads"] = True
        with self.assertRaisesRegex(contract.ContractError, "third-party"):
            contract.validate_job(changed)

    def test_rejects_paid_or_alternative_compute(self):
        for provider in ("runpod", "sheepit", "local", "self-hosted", "github-larger-runner"):
            with self.subTest(provider=provider):
                changed = copy.deepcopy(self.job)
                changed["runner_policy"]["provider"] = provider
                with self.assertRaises(contract.ContractError):
                    contract.validate_job(changed)

    def test_rejects_plaintext_creative_artifacts(self):
        changed = copy.deepcopy(self.job)
        changed["security"]["plaintext_creative_artifacts_allowed"] = True
        with self.assertRaisesRegex(contract.ContractError, "plaintext"):
            contract.validate_job(changed)

    def test_requires_owner_encryption_identity_for_production(self):
        changed = copy.deepcopy(self.job)
        changed["security"]["fail_closed_without_identity"] = False
        with self.assertRaisesRegex(contract.ContractError, "fail closed"):
            contract.validate_job(changed)

    def test_execution_is_preview_acceptance_only(self):
        result = contract.validate_job(self.job)
        execution = result["execution"] if "execution" in result else self.job["execution"]
        self.assertTrue(execution["preview_acceptance_dispatch"])
        self.assertFalse(execution["production_dispatch"])
        self.assertTrue(execution["final_profile_benchmark_samples_only"])
        self.assertFalse(execution["full_1080p_film_production_on_github_actions"])

    def test_rejects_full_production_dispatch(self):
        changed = copy.deepcopy(self.job)
        changed["execution"]["production_dispatch"] = True
        with self.assertRaisesRegex(contract.ContractError, "not authorized"):
            contract.validate_job(changed)

    def test_rejects_nonzero_cost(self):
        changed = copy.deepcopy(self.job)
        changed["runner_policy"]["cost_usd"] = 0.01
        with self.assertRaisesRegex(contract.ContractError, "zero-cost"):
            contract.validate_job(changed)

    def test_requires_all_nine_canonical_film_source_pins(self):
        changed = copy.deepcopy(self.job)
        changed["film"]["source_documents"].pop()
        with self.assertRaisesRegex(contract.ContractError, "nine"):
            contract.validate_job(changed)

    def test_rejects_stale_pipeline_baseline(self):
        changed = copy.deepcopy(self.job)
        changed["dependencies"]["production_pipeline_baseline"] = "0" * 40
        with self.assertRaisesRegex(contract.ContractError, "baseline"):
            contract.validate_job(changed)


if __name__ == "__main__":
    unittest.main()
