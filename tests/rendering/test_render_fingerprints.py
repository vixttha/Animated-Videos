from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.render_fingerprints import build_scene_fingerprint, build_settings_fingerprint


class RenderFingerprintTests(unittest.TestCase):
    def test_scene_fingerprint_binds_specification_and_exact_blend_bytes(self):
        first = {"scene_spec_fingerprint_sha256": "a" * 64, "scene_sha256": "b" * 64}
        second = {"scene_spec_fingerprint_sha256": "a" * 64, "scene_sha256": "c" * 64}
        self.assertNotEqual(build_scene_fingerprint(first), build_scene_fingerprint(second))

    def test_settings_fingerprint_binds_profile_engine_and_version(self):
        preview = build_settings_fingerprint("preview", "CYCLES", 16, "5.2.5 LTS")
        final = build_settings_fingerprint("final", "CYCLES", 16, "5.2.5 LTS")
        eevee = build_settings_fingerprint("preview", "BLENDER_EEVEE_NEXT", 16, "5.2.5 LTS")
        self.assertNotEqual(preview, final)
        self.assertNotEqual(preview, eevee)

    def test_final_profile_denoising_is_part_of_settings_fingerprint(self):
        denoised = build_settings_fingerprint("final", "CYCLES", 16, "5.2.5 LTS", denoising=True)
        raw = build_settings_fingerprint("final", "CYCLES", 16, "5.2.5 LTS", denoising=False)
        preview = build_settings_fingerprint("preview", "CYCLES", 16, "5.2.5 LTS")
        self.assertNotEqual(denoised, raw)
        self.assertNotEqual(preview, denoised)

    def test_rejects_unpinned_blender_version(self):
        with self.assertRaises(ValueError):
            build_settings_fingerprint("preview", "CYCLES", 16, "5.3.0")


if __name__ == "__main__":
    unittest.main()
