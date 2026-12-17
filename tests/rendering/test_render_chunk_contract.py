from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class RenderChunkContractTests(unittest.TestCase):
    def test_render_chunk_exposes_explicit_profile_denoising(self):
        source = (ROOT / "scripts/rendering/render_chunk.py").read_text(encoding="utf-8")
        self.assertIn('argparse.BooleanOptionalAction', source)
        self.assertIn('selected_denoising = profile == "final" if denoising is None else denoising', source)
        self.assertIn('scene.cycles.use_denoising = selected_denoising', source)
        self.assertIn('"denoising": selected_denoising if engine == "CYCLES" else None', source)

    def test_final_profile_is_not_unbounded_in_the_github_workflow(self):
        workflow = (ROOT / ".github/workflows/v002-adaptive-render.yml").read_text(encoding="utf-8")
        self.assertIn("options: [preview]", workflow)
        finalizer = (ROOT / "scripts/rendering/finalize.py").read_text(encoding="utf-8")
        self.assertIn('os.environ.get("GITHUB_ACTIONS") == "true" and profile == "final"', finalizer)


if __name__ == "__main__":
    unittest.main()
