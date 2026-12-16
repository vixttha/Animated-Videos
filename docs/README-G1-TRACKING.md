# G1 tracking

GitHub issue: https://github.com/vixttha/Animated-Videos/issues/2

Initial attempt: https://github.com/vixttha/Animated-Videos/actions/runs/49901584819. It stopped at setup-python after Python 3.12.16 installed because `cache: false` is not a supported action input. The correction removed that input and a duplicated disk preflight.

One owner-authorized rerun: https://github.com/vixttha/Animated-Videos/actions/runs/49904362891. Python 3.12.16 setup and BART 0.0.3 installation passed. BART test discovery discovered 63 tests: 62 passed and one errored because the nested BART checkout root was not on the Python import path for `scripts.verify_release_approval`. The test and implementation file both exist in the pinned BART snapshot. The workflow was launched from the outer Animated-Videos repository root, causing the nested repository's `scripts` module not to resolve.

The Blender download, FFmpeg build, asset-to-video test, rendering, encoding, selective recovery, and clean-runner reproduction were skipped. Smallest proposed future correction: run BART test discovery from `vendor/BART` (with `-s tests`) or add `vendor/BART` to `PYTHONPATH`. Preserve the test; do not exclude it to obtain a green result.

The single authorized rerun is consumed. No further execution is permitted without new explicit owner authorization. Stop at G1 evidence review.
