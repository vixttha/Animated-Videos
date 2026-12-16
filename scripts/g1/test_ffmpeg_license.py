from __future__ import annotations

import unittest

from verify_ffmpeg_license import validate_license_text


class FfmpegLicenseTests(unittest.TestCase):
    def test_accepts_upstream_lgpl_21_notice_split_across_lines(self):
        text = """ffmpeg is free software; you can redistribute it and/or
modify it under the terms of the GNU Lesser General Public
License as published by the Free Software Foundation; either
version 2.1 of the License, or (at your option) any later version."""
        normalized = validate_license_text(text)
        self.assertIn("GNU Lesser General Public License", normalized)

    def test_accepts_lgplv3_notice(self):
        text = "GNU Lesser General Public License version 3 or later"
        self.assertIn("version 3", validate_license_text(text))

    def test_rejects_gplv2(self):
        with self.assertRaisesRegex(ValueError, "GPL rather than"):
            validate_license_text("GNU General Public License version 2 or later")

    def test_rejects_gplv3(self):
        with self.assertRaisesRegex(ValueError, "GPL rather than"):
            validate_license_text("GNU General Public License version 3 or later")

    def test_rejects_nonfree_declaration(self):
        with self.assertRaisesRegex(ValueError, "nonfree"):
            validate_license_text("This version has nonfree parts compiled in. Therefore it is not legally redistributable.")

    def test_rejects_missing_lgpl_declaration(self):
        with self.assertRaisesRegex(ValueError, "expected LGPL"):
            validate_license_text("FFmpeg version 9.1")


if __name__ == "__main__":
    unittest.main()
