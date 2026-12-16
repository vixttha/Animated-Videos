from __future__ import annotations

import unittest
from pathlib import Path

from run_g1 import ffmpeg_full_decode_command


class FfmpegFullDecodeCommandTests(unittest.TestCase):
    def test_null_muxer_uses_existing_mpeg4_encoder_explicitly(self):
        self.assertEqual(
            ffmpeg_full_decode_command("ffmpeg", Path("clip.mp4")),
            ["ffmpeg", "-v", "error", "-i", "clip.mp4", "-c:v", "mpeg4", "-f", "null", "/dev/null"],
        )

    def test_command_uses_exact_supplied_video_path(self):
        video = Path("/tmp/g1 output/test.mp4")
        command = ffmpeg_full_decode_command("/opt/ffmpeg/bin/ffmpeg", video)
        self.assertEqual(command[0], "/opt/ffmpeg/bin/ffmpeg")
        self.assertEqual(command[4], str(video))
        self.assertEqual(command[5:8], ["-c:v", "mpeg4", "-f"])


if __name__ == "__main__":
    unittest.main()
