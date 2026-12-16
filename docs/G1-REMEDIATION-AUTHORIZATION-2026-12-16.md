# G1 remediation authorization — 2026-12-16

The owner explicitly authorized: **“address this small integration defect next and then test Blender and FFmpeg.”**

## Authorized scope

- Repository: `vixttha/Animated-Videos`
- Branch: `Production-Pipeline`
- Baseline: `d86c32c14a11aacc6d83abc62c7cf7a04c124c5d`
- Previous failed workflow: [#49904362891](https://github.com/vixttha/Animated-Videos/actions/runs/49904362891)
- Pinned BART consumer snapshot: `fae54ebc84eddf921277b92e5afb9b2305bc9f41`
- Pinned BART upstream source: `e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb`

## Root cause and correction

The prior consumer workflow ran `python -m unittest discover -s vendor/BART/tests` from the outer Animated-Videos repository root. The pinned BART test `tests/test_release_approval.py` imports `scripts.verify_release_approval`, which is a module relative to the nested BART repository root. The test and implementation both exist in the pinned snapshot; the nested root was missing from Python's import path.

The authorized correction adds `scripts/g1/run_bart_tests.sh`. It verifies the expected BART project/test/implementation files, changes the working directory to `vendor/BART`, and runs the complete `tests/test_*.py` suite. The G1 workflow calls this helper. No BART test, implementation, expected behavior, or acceptance threshold is altered.

This matches the upstream BART CI execution model, which runs `python -m unittest discover -s tests -p "test_*.py" -v` from the BART repository root.

## One authorized workflow execution

After the remediation commit, exactly one new G1 workflow execution is authorized. It consists of the existing sequential primary and clean-reproduction jobs:

1. Run the full pinned BART suite from the correct repository root.
2. Only if BART passes, verify Blender 5.2.5 archive checksum and execute the approved BART asset creation/inspection/repair/conversion and Blender scene/render test.
3. Verify the FFmpeg 9.1 official source signature and build the minimal no-GPL/no-nonfree configuration.
4. Encode the 24-frame MP4, verify metadata and complete decode, and validate selective recovery of frames 5, 12, and 19.
5. Only if the primary job passes, run the sequential clean-runner 24-frame reproduction and compare against the approved image tolerances.

## Preserved boundaries

- One agent; one branch; one workflow concurrency group.
- Standard public GitHub-hosted Ubuntu 24.04 runners, CPU only, no GPU, secrets, paid infrastructure, or external repository writes.
- Existing BART snapshot, 18 G1 acceptance criteria, pinned toolchain, test coverage, resource limits, and acceptance thresholds remain unchanged.
- Stop at the first failed gate. No automatic retry and no further workflow execution without new explicit owner authorization.
- No main merge, PR, release, G2, The Seedkeeper final creative rendering, or public publication.

The original attempt and first owner-authorized rerun remain historical evidence. This is a separate, newly granted authorization for one remediation execution.
