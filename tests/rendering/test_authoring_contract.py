from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.author_av0001 import build_scene_spec, validate_scene_manifest
from scripts.rendering.render_chunk import parse_frames


class AV0001AuthoringContractTests(unittest.TestCase):
    def test_authoring_uses_lossless_maximum_png_compression(self):
        source = (ROOT / "scripts/rendering/author_av0001.py").read_text(encoding="utf-8")
        self.assertIn('"png_compression": spec["render_defaults"]["png_compression"]', source)
        for setting in ("cycles_seed", "adaptive_sampling", "denoising", "threads_mode", "fps_base"):
            self.assertIn(f'"{setting}":', source)
        self.assertIn('"cycles_seed": 41', source)
        self.assertIn('"adaptive_sampling": False', source)
        self.assertIn('"threads_mode": "AUTO"', source)
        self.assertIn('scene.render.image_settings.compression = spec["render_defaults"]["png_compression"]', source)

    def test_rendering_cli_scripts_import_when_executed_by_file_path(self):
        for script in ("benchmark.py", "render_chunk.py", "author_av0001.py", "inspect_av0001.py", "verify_sources.py", "finalize.py", "synthetic_fixture.py", "integration_assemble.py", "preview_finalizer_smoke.py"):
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "rendering" / script), "--help"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_scene_spec_covers_canonical_asset_identities(self):
        spec = build_scene_spec("preview")
        ids = {asset["asset_id"] for asset in spec["assets"]}
        self.assertTrue({
            "AV-0001-CHAR-001",
            "AV-0001-RIG-CHAR-001",
            "AV-0001-ENV-PLANT-001",
            "AV-0001-PROP-POT-001",
            "AV-0001-ENV-GREENHOUSE-001",
            "AV-0001-CAM-001",
            "AV-0001-LGT-001",
            "AV-0001-ANIM-001",
        }.issubset(ids))

    def test_scene_spec_preserves_six_second_144_frame_timeline(self):
        spec = build_scene_spec("preview")
        self.assertEqual(spec["timeline"], {
            "frame_start": 1, "frame_end": 144, "frame_count": 144,
            "frame_rate": 24, "duration_seconds": 6, "shot_count": 1,
            "audio_required": False,
        })

    def test_scene_spec_has_the_complete_rig_and_low_camera_contract(self):
        spec = build_scene_spec("preview")
        self.assertEqual(spec["rig"]["hierarchy"], [
            "ROOT", "TORSO", "HEAD_YAW", "HEAD_PITCH",
            "LAMP_SHOULDER", "LAMP_ELBOW", "LAMP_PITCH", "LAMP_HOUSING",
        ])
        self.assertEqual(spec["camera"]["height_m"], 0.36)
        self.assertEqual(spec["camera"]["lens_mm"], 45)
        self.assertFalse(spec["render_defaults"]["denoising"])
        self.assertTrue(build_scene_spec("final")["render_defaults"]["denoising"])

    def test_authoring_runs_an_independent_saved_scene_inspection(self):
        source = (ROOT / "scripts/rendering/author_av0001.py").read_text(encoding="utf-8")
        inspector = (ROOT / "scripts/rendering/inspect_av0001.py").read_text(encoding="utf-8")
        self.assertIn("from scripts.rendering.inspect_av0001 import inspect_scene", source)
        self.assertIn("bpy.ops.wm.open_mainfile", source)
        self.assertIn("both feet must be fixed", inspector)
        self.assertIn("maintenance spotlight", inspector)
        self.assertIn("world_to_camera_view", inspector)

    def test_robot_envelope_and_plant_dimensions_match_specification(self):
        spec = build_scene_spec("preview")
        assets = {asset["asset_id"]: asset for asset in spec["assets"]}
        self.assertEqual(assets["AV-0001-CHAR-001"]["height_m"], 0.55)
        self.assertEqual(assets["AV-0001-ENV-PLANT-001"]["leaf_count_min"], 3)
        self.assertEqual(assets["AV-0001-ENV-PLANT-001"]["leaf_count_max"], 5)
        self.assertEqual(assets["AV-0001-PROP-POT-001"]["height_m"], 0.19)

    def test_root_and_feet_are_fixed_and_lamp_ramp_matches_storyboard(self):
        spec = build_scene_spec("preview")
        self.assertTrue(spec["rig"]["root_fixed"])
        self.assertTrue(spec["rig"]["feet_fixed"])
        self.assertEqual(spec["animation"]["lamp_light_ramp"], {
            "start_frame": 73, "end_frame": 96,
        })

    def test_scene_manifest_rejects_missing_asset_or_timeline(self):
        spec = build_scene_spec("preview")
        changed = dict(spec)
        changed["assets"] = spec["assets"][:-1]
        with self.assertRaisesRegex(ValueError, "asset"):
            validate_scene_manifest(changed)

    def test_final_profile_is_1920_by_1080(self):
        spec = build_scene_spec("final")
        self.assertEqual(spec["profile"]["resolution"], [1920, 1080])

    def test_frame_parser_accepts_ordered_unique_frames(self):
        self.assertEqual(parse_frames("1,2,8,144"), [1, 2, 8, 144])

    def test_frame_parser_rejects_duplicates_and_out_of_range(self):
        for value in ("1,1,2", "0,1", "1,145", "", "1,,2"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_frames(value)


if __name__ == "__main__":
    unittest.main()
