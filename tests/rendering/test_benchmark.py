from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.benchmark import parse_frame_list


class BenchmarkFrameListTests(unittest.TestCase):
    def test_parses_numeric_frame_list(self):
        self.assertEqual(parse_frame_list("1,36,72,144"), [1, 36, 72, 144])

    def test_rejects_duplicate_out_of_range_and_empty_lists(self):
        for value in ("1,1,2", "0,1", "1,145", ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_frame_list(value)


if __name__ == "__main__":
    unittest.main()
