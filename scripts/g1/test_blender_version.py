from __future__ import annotations

import unittest

from run_g1 import blender_version_matches


class BlenderVersionTests(unittest.TestCase):
    def test_accepts_exact_numeric_version(self):
        self.assertTrue(blender_version_matches("5.2.5", "5.2.5"))

    def test_accepts_official_lts_suffix(self):
        self.assertTrue(blender_version_matches("5.2.5 LTS", "5.2.5"))

    def test_rejects_different_patch_version(self):
        self.assertFalse(blender_version_matches("5.2.4 LTS", "5.2.5"))

    def test_rejects_different_minor_version(self):
        self.assertFalse(blender_version_matches("5.3.0", "5.2.5"))

    def test_rejects_unapproved_suffix(self):
        self.assertFalse(blender_version_matches("5.2.5 Beta", "5.2.5"))

    def test_rejects_empty_or_malformed_version(self):
        self.assertFalse(blender_version_matches("", "5.2.5"))
        self.assertFalse(blender_version_matches("5.2.5 LTS Beta", "5.2.5"))


if __name__ == "__main__":
    unittest.main()
