# G1 tracking

GitHub issue: https://github.com/vixttha/Animated-Videos/issues/2

Initial attempt: https://github.com/vixttha/Animated-Videos/actions/runs/49901584819. It stopped at setup-python after Python 3.12.16 installed because `cache: false` is not a supported action input. The correction removed that input and a duplicated disk preflight.

One owner-authorized rerun: https://github.com/vixttha/Animated-Videos/actions/runs/49904362891. Python 3.12.16 setup and BART 0.0.3 installation passed. BART test discovery discovered 63 tests: 62 passed and one errored because the nested BART checkout root was not on the Python import path for `scripts.verify_release_approval`. The test and implementation file both exist in the pinned BART snapshot. The workflow was launched from the outer Animated-Videos repository root, causing the nested repository's `scripts` module not to resolve.

The Blender download, FFmpeg build, asset-to-video test, rendering, encoding, selective recovery, and clean-runner reproduction were skipped. Smallest proposed future correction: run BART test discovery from `vendor/BART` (with `-s tests`) or add `vendor/BART` to `PYTHONPATH`. Preserve the test; do not exclude it to obtain a green result.

The single authorized rerun is consumed. No further execution is permitted without new explicit owner authorization. Stop at G1 evidence review.


## New owner authorization — remediation and G1 toolchain test (2026-12-16)

The owner explicitly instructed: **“address this small integration defect next and then test Blender and FFmpeg.”** This is a new authorization after workflow run #49904362891 and permits one remediation commit plus one additional G1 workflow execution. No automatic retry or further execution is authorized.

The failure was caused by running `python -m unittest discover -s vendor/BART/tests` from the outer Animated-Videos root. The pinned BART test imports `scripts.verify_release_approval`, and both that test and implementation exist in the exact pinned BART snapshot. Upstream BART CI runs discovery from the BART repository root. The consumer now uses `scripts/g1/run_bart_tests.sh`, which verifies the expected pinned files and runs the complete `tests/test_*.py` suite with the working directory set to `vendor/BART`. The test and implementation are not modified or excluded.

The single new workflow execution will proceed to Blender 5.2.5 and signed minimal FFmpeg 9.1 only after the complete BART suite passes. It then performs the approved BART asset pipeline, 24-frame CPU Blender render, selective recovery, MP4 assembly/full decode, and sequential clean-runner reproduction. Stop at the first failed gate, preserve all evidence, and request fresh authorization before any further execution.
