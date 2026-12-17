from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering import finalize


class FinalizerCliContractTests(unittest.TestCase):
    def test_cli_exposes_required_render_plan_argument(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["finalize.py", "--help"]), contextlib.redirect_stdout(output):
            with self.assertRaises(SystemExit) as raised:
                finalize.main()
        self.assertEqual(raised.exception.code, 0)
        self.assertIn("--render-plan", output.getvalue())

    def test_finalizer_requires_a_real_benchmark_and_matching_samples(self):
        source = (ROOT / "scripts/rendering/finalize.py").read_text(encoding="utf-8")
        self.assertIn('render_plan.get("benchmark_status") != "benchmark_completed"', source)
        self.assertIn('render_plan.get("selected_samples") != samples', source)


if __name__ == "__main__":
    unittest.main()
