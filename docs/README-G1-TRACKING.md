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


## Remediation workflow #49907081410 — FFmpeg blocker (2026-12-16)

Workflow: https://github.com/vixttha/Animated-Videos/actions/runs/49907081410. Remediation commit: `162d1e918b29b261c97f7898f4e0e1c867aec3eb`.

- BART: all 67 tests passed when run from the nested BART root.
- Blender: official Blender 5.2.5 archive checksum passed.
- FFmpeg: official 9.1 source signature verified; compilation and installation completed; the post-build license check failed because its grep expects `GNU Lesser General Public License` as one contiguous line while FFmpeg's LGPL 2.1 notice splits that phrase across a newline.
- Latent configuration defect: FFmpeg configure warned that `png_decoder` was disabled because `inflate_wrapper` was not satisfied. Upstream n9.1 declares `inflate_wrapper_deps="zlib"` and `png_decoder_select="inflate_wrapper"`. Adding zlib would change the existing no-external-library boundary.
- Not reached: BART asset create/inspect/repair/convert, Blender scene/frame rendering, FFmpeg MP4 assembly/decode, selective recovery, artifact upload, and clean-runner reproduction.

Proposed boundary-preserving correction for owner review: use Python standard-library PNG decoding to produce lossless PPM intermediates, enable FFmpeg's built-in PPM decoder, and keep the original validated PNGs as the authoritative outputs. Separately make the LGPL text guard whitespace/newline tolerant. This proposal is not implemented. The newly authorized workflow execution is consumed; no additional code change or workflow execution is authorized without fresh owner approval.
