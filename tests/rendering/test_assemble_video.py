from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.assemble_video import validate_probe, build_ffmpeg_command


VALID_PROBE = {
    "streams": [{
        "codec_type": "video", "codec_name": "mpeg4", "width": 1920, "height": 1080,
        "r_frame_rate": "24/1", "avg_frame_rate": "24/1", "nb_frames": "144",
    }],
    "format": {"duration": "6.000000"},
}


class AssembleVideoTests(unittest.TestCase):
    def test_accepts_exact_silent_six_second_delivery(self):
        result = validate_probe(VALID_PROBE, "final")
        self.assertTrue(result["valid"])
        self.assertEqual(result["frame_count"], 144)
        self.assertEqual(result["duration_seconds"], 6.0)

    def test_rejects_unexpected_audio_stream(self):
        changed = copy.deepcopy(VALID_PROBE)
        changed["streams"].append({"codec_type": "audio", "codec_name": "aac"})
        with self.assertRaisesRegex(ValueError, "audio"):
            validate_probe(changed, "final")

    def test_rejects_wrong_dimensions_fps_frames_and_duration(self):
        changes = [
            ("width", 1280),
            ("height", 720),
            ("r_frame_rate", "30/1"),
            ("nb_frames", "143"),
        ]
        for key, value in changes:
            with self.subTest(key=key):
                changed = copy.deepcopy(VALID_PROBE)
                changed["streams"][0][key] = value
                with self.assertRaises(ValueError):
                    validate_probe(changed, "final")
        changed = copy.deepcopy(VALID_PROBE)
        changed["format"]["duration"] = "5.5"
        with self.assertRaisesRegex(ValueError, "duration"):
            validate_probe(changed, "final")

    def test_preview_profile_is_640_by_360(self):
        probe = {
            "streams": [{
                "codec_type": "video", "codec_name": "mpeg4", "width": 640, "height": 360,
                "r_frame_rate": "24/1", "avg_frame_rate": "24/1", "nb_frames": "144",
            }],
            "format": {"duration": "6.000000"},
        }
        self.assertTrue(validate_probe(probe, "preview")["valid"])

    def test_ffmpeg_command_uses_exact_numbered_ppm_sequence(self):
        command = build_ffmpeg_command("ffmpeg", Path("/tmp/frames"), Path("/tmp/output.mp4"), "final")
        self.assertIn("/tmp/frames/frame_%04d.ppm", command)
        self.assertIn("24", command)
        self.assertEqual(command[-1], "/tmp/output.mp4")


if __name__ == "__main__":
    unittest.main()
