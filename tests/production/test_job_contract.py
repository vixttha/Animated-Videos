from __future__ import annotations

import ast
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "production"))

import job_contract as contract  # noqa: E402


class ProductionJobContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = contract.load_json(ROOT / "production" / "jobs" / "AV-0001-the-seedkeeper.json")
        cls.schema = json.loads((ROOT / "schemas" / "production" / "production-job.schema.json").read_text(encoding="utf-8"))
        cls.inventory_schema = json.loads((ROOT / "schemas" / "production" / "frame-inventory.schema.json").read_text(encoding="utf-8"))

    def clone(self):
        return copy.deepcopy(self.job)

    def test_01_authorized_manifest_validates(self):
        contract.validate_job(self.job)

    def test_02_schema_declares_closed_top_level_contract(self):
        self.assertEqual(self.schema["additionalProperties"], False)
        self.assertEqual(set(self.schema["required"]), set(self.job))
        self.assertEqual(set(self.schema["properties"]), set(self.job))

    def test_02b_inventory_schema_is_closed_and_requires_unique_frame_identity_fields(self):
        self.assertFalse(self.inventory_schema["additionalProperties"])
        self.assertEqual(set(self.inventory_schema["required"]), {"schema_version", "profile_id", "frames"})
        frame_item = self.inventory_schema["properties"]["frames"]["items"]
        self.assertFalse(frame_item["additionalProperties"])
        self.assertEqual(set(frame_item["required"]), {"frame", "valid"})
        self.assertEqual(frame_item["properties"]["frame"]["maximum"], 144)
        self.assertEqual(frame_item["properties"]["frame"]["minimum"], 1)
        self.assertEqual(frame_item["allOf"][0]["then"]["required"], ["sha256"])

    def test_03_exact_144_frame_inclusive_timeline(self):
        timeline = self.job["timeline"]
        self.assertEqual(timeline["frame_end"] - timeline["frame_start"] + 1, 144)
        self.assertEqual(timeline["frame_count"], 144)
        self.assertEqual(timeline["duration_seconds"] * timeline["frame_rate"], 144)

    def test_04_storyboard_has_six_contiguous_24_frame_beats(self):
        beats = self.job["storyboard"]
        self.assertEqual(len(beats), 6)
        self.assertEqual([(b["frame_start"], b["frame_end"]) for b in beats], [(1, 24), (25, 48), (49, 72), (73, 96), (97, 120), (121, 144)])
        self.assertEqual(sum(b["frame_end"] - b["frame_start"] + 1 for b in beats), 144)

    def test_05_preview_and_final_profiles_are_correct(self):
        self.assertEqual((self.job["profiles"]["preview"]["width"], self.job["profiles"]["preview"]["height"]), (640, 360))
        self.assertEqual((self.job["profiles"]["final"]["width"], self.job["profiles"]["final"]["height"]), (1920, 1080))
        for profile in self.job["profiles"].values():
            self.assertEqual(profile["frame_rate"], 24)
            self.assertEqual(profile["frame_start"], 1)
            self.assertEqual(profile["frame_end"], 144)
            self.assertEqual(profile["width"] * 9, profile["height"] * 16)

    def test_06_manifest_fingerprint_is_key_order_independent(self):
        reversed_top = dict(reversed(list(self.job.items())))
        self.assertEqual(contract.fingerprint(self.job), contract.fingerprint(reversed_top))

    def test_07_manifest_fingerprint_changes_when_content_changes(self):
        changed = self.clone()
        changed["timeline"]["frame_rate"] = 25
        self.assertNotEqual(contract.fingerprint(self.job), contract.fingerprint(changed))

    def test_08_unknown_top_level_property_is_rejected(self):
        changed = self.clone()
        changed["unreviewed_extension"] = True
        with self.assertRaisesRegex(contract.ContractError, "unknown keys"):
            contract.validate_job(changed)

    def test_09_malformed_film_source_sha_is_rejected(self):
        changed = self.clone()
        changed["film"]["source_commit"] = "not-a-commit"
        with self.assertRaisesRegex(contract.ContractError, "SHA-1"):
            contract.validate_job(changed)

    def test_10_unapproved_film_source_commit_is_rejected(self):
        changed = self.clone()
        changed["film"]["source_commit"] = "0" * 40
        with self.assertRaisesRegex(contract.ContractError, "reconciled specification snapshot"):
            contract.validate_job(changed)

    def test_11_render_authority_cannot_be_enabled_in_manifest(self):
        changed = self.clone()
        changed["execution"]["creative_render_authorized"] = True
        with self.assertRaisesRegex(contract.ContractError, "must be false"):
            contract.validate_job(changed)

    def test_12_worker_or_dispatch_cannot_be_enabled(self):
        for key in ("authorized_worker", "dispatch_allowed", "github_actions_creative_rendering_allowed"):
            with self.subTest(key=key):
                changed = self.clone()
                changed["execution"][key] = True
                with self.assertRaises(contract.ContractError):
                    contract.validate_job(changed)

    def test_13_external_creative_assets_remain_prohibited(self):
        changed = self.clone()
        changed["rights"]["original_assets_only"] = False
        with self.assertRaises(contract.ContractError):
            contract.validate_job(changed)

    def test_14_public_creative_asset_writes_remain_prohibited(self):
        changed = self.clone()
        changed["rights"]["public_repository_creative_assets_allowed"] = True
        with self.assertRaises(contract.ContractError):
            contract.validate_job(changed)

    def test_15_av_law_001_remains_unresolved(self):
        changed = self.clone()
        changed["rights"]["av_law_001"] = "resolved_by_assumption"
        with self.assertRaises(contract.ContractError):
            contract.validate_job(changed)

    def test_16_plan_is_deterministic_and_dry_run_only(self):
        first = contract.build_plan(self.job, "preview")
        second = contract.build_plan(self.job, "preview")
        self.assertEqual(first, second)
        self.assertEqual(first["plans"][0]["frame_count"], 144)
        self.assertEqual(len(first["plans"][0]["frame_tasks"]), 144)
        self.assertFalse(first["execution_gate"]["dispatch_allowed"])
        self.assertFalse(first["execution_gate"]["render_commands_emitted"])
        self.assertFalse(first["execution_gate"]["creative_compute_started"])

    def test_17_both_profiles_are_planned_without_execution(self):
        result = contract.build_plan(self.job, "both")
        self.assertEqual([p["profile"]["id"] for p in result["plans"]], ["preview-640x360-24fps", "final-target-1920x1080-24fps"])
        self.assertEqual([p["frame_count"] for p in result["plans"]], [144, 144])

    def test_18_recovery_plan_retains_valid_frames_and_marks_only_missing_or_invalid(self):
        inventory = {
            "schema_version": "1.0.0",
            "profile_id": self.job["profiles"]["preview"]["id"],
            "frames": [
                {"frame": 1, "valid": True, "sha256": "a" * 64},
                {"frame": 2, "valid": True, "sha256": "b" * 64},
                {"frame": 3, "valid": False, "sha256": "c" * 64},
                {"frame": 144, "valid": True, "sha256": "d" * 64},
            ],
        }
        plan = contract.build_plan(self.job, "preview", inventory)["plans"][0]
        self.assertEqual(plan["recovery"]["retained_frames"], [1, 2, 144])
        self.assertEqual(plan["recovery"]["invalid_frames"], [3])
        self.assertEqual(plan["recovery"]["missing_frames"], list(range(4, 144)))
        self.assertEqual(plan["recovery"]["frames_to_regenerate"], list(range(3, 144)))
        self.assertEqual(plan["frame_tasks"][0]["action"], "retain")
        self.assertEqual(plan["frame_tasks"][2]["action"], "regenerate_when_authorized")
        self.assertEqual(plan["frame_tasks"][3]["action"], "render_when_authorized")

    def test_19_duplicate_inventory_frame_is_rejected(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["preview"]["id"], "frames": [{"frame": 1, "valid": True, "sha256": "a" * 64}, {"frame": 1, "valid": False}]}
        with self.assertRaisesRegex(contract.ContractError, "duplicate inventory frame"):
            contract.build_plan(self.job, "preview", inventory)

    def test_20_inventory_outside_frame_range_is_rejected(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["preview"]["id"], "frames": [{"frame": 145, "valid": False}]}
        with self.assertRaisesRegex(contract.ContractError, "outside authorized range"):
            contract.build_plan(self.job, "preview", inventory)

    def test_21_valid_inventory_frame_requires_sha256(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["preview"]["id"], "frames": [{"frame": 1, "valid": True}]}
        with self.assertRaisesRegex(contract.ContractError, "requires sha256"):
            contract.build_plan(self.job, "preview", inventory)

    def test_22_inventory_profile_must_match_selected_profile(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["final"]["id"], "frames": []}
        with self.assertRaisesRegex(contract.ContractError, "does not match selected profile"):
            contract.build_plan(self.job, "preview", inventory)

    def test_23_inventory_rejects_unknown_fields(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["preview"]["id"], "frames": [{"frame": 1, "valid": False, "local_path": "/tmp/secret.blend"}]}
        with self.assertRaisesRegex(contract.ContractError, "unknown keys"):
            contract.build_plan(self.job, "preview", inventory)

    def test_24_both_profiles_cannot_share_one_profile_inventory(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["preview"]["id"], "frames": []}
        with self.assertRaisesRegex(contract.ContractError, "select one profile"):
            contract.build_plan(self.job, "both", inventory)

    def test_25_json_duplicate_keys_are_rejected(self):
        path = ROOT / "duplicate-key-test.json"
        try:
            path.write_text('{"schema_version":"1.0.0","schema_version":"2.0.0"}', encoding="utf-8")
            with self.assertRaisesRegex(contract.ContractError, "duplicate JSON object key"):
                contract.load_json(path)
        finally:
            path.unlink(missing_ok=True)

    def test_25b_profile_boolean_cannot_masquerade_as_frame_number(self):
        changed = self.clone()
        changed["profiles"]["preview"]["frame_start"] = True
        with self.assertRaisesRegex(contract.ContractError, "must be an integer"):
            contract.validate_job(changed)

    def test_25c_non_object_inventory_entry_is_rejected(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["preview"]["id"], "frames": [None]}
        with self.assertRaisesRegex(contract.ContractError, "must be an object"):
            contract.build_plan(self.job, "preview", inventory)

    def test_25d_malformed_inventory_sha256_is_rejected(self):
        inventory = {"schema_version": "1.0.0", "profile_id": self.job["profiles"]["preview"]["id"], "frames": [{"frame": 1, "valid": False, "sha256": "bad"}]}
        with self.assertRaisesRegex(contract.ContractError, "SHA-256"):
            contract.build_plan(self.job, "preview", inventory)

    def test_25e_unassessed_plan_does_not_claim_frames_exist(self):
        plan = contract.build_plan(self.job, "preview")["plans"][0]
        self.assertTrue(all(item["state"] == "unassessed" and item["action"] == "await_inventory" for item in plan["frame_tasks"]))
        self.assertEqual(plan["recovery"]["frames_to_regenerate"], [])

    def test_25f_complete_valid_inventory_requires_no_regeneration(self):
        inventory = {
            "schema_version": "1.0.0",
            "profile_id": self.job["profiles"]["preview"]["id"],
            "frames": [{"frame": frame, "valid": True, "sha256": f"{frame:064x}"} for frame in range(1, 145)],
        }
        plan = contract.build_plan(self.job, "preview", inventory)["plans"][0]
        self.assertEqual(len(plan["recovery"]["retained_frames"]), 144)
        self.assertEqual(plan["recovery"]["frames_to_regenerate"], [])

    def test_26_runtime_module_imports_only_standard_library(self):
        tree = ast.parse((ROOT / "scripts" / "production" / "job_contract.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        allowed = set(sys.stdlib_module_names) | {"__future__"}
        self.assertLessEqual(imported, allowed)


if __name__ == "__main__":
    unittest.main()
