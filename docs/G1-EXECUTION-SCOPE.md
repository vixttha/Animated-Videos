# G1 — Minimum Production Capability

**Status:** The BART import-path remediation is committed at `162d1e918b29b261c97f7898f4e0e1c867aec3eb`. Workflow [#49907081410](https://github.com/vixttha/Animated-Videos/actions/runs/49907081410) passed all 67 pinned BART tests and Blender 5.2.5 archive SHA-256 verification. FFmpeg 9.1's official source signature verified, and the source compiled and installed, but the post-build license guard failed: FFmpeg's LGPL 2.1 `-L` notice splits `GNU Lesser General Public` and `License` across lines, while the script searches for the contiguous phrase. The configure output also warned that `png_decoder` was disabled because `inflate_wrapper` was unsatisfied; upstream FFmpeg declares `inflate_wrapper_deps="zlib"`. Thus the current no-external-library build cannot decode the PNG frame sequence. The actual BART asset pipeline, Blender scene/frame rendering, FFmpeg MP4 encoding/full decode, selective recovery, and clean-runner reproduction were not reached. The newly authorized workflow execution is consumed; no further execution is authorized without fresh owner approval.

## Purpose

Demonstrate that the repository can reproducibly exercise a minimal asset-to-video software pipeline: BART creates/inspects/repairs/converts a simple asset; Blender constructs a scene, animates it, and renders a short frame sequence; FFmpeg assembles and validates the test video; a separate clean runner reproduces the frames. The one-second cube is a software-test fixture, not The Seedkeeper or a creative film.

## Exact workspace and authority

- Repository: `vixttha/Animated-Videos`.
- Branch: `Production-Pipeline`.
- Tracking issue: https://github.com/vixttha/Animated-Videos/issues/2.
- Parent baseline: `main` commit `9335fdf77d64a466bb684d3ecc84234562f41ade`.
- BART consumer snapshot: branch commit `fae54ebc84eddf921277b92e5afb9b2305bc9f41`; embedded upstream source commit `e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb`; package version `0.0.3`.
- One agent; two sequential GitHub-hosted jobs, never concurrent: primary test and clean reproduction. The workflow is push-triggered only when a commit to `Production-Pipeline` begins with `[run-g1]` and changes `scripts/g1/**`; documentation-only or workflow-only corrective commits do not run it. A further run after a failure requires explicit owner authorization.
- Main, other branches, upstream repositories, and permanent lifecycle states are not modified. No PR or merge.
- No secrets, write tokens, external assets, music, fonts, paid services, GPU, scheduled jobs, or automatic retries.

## Hosted-runner policy boundary

GitHub documents standard public-repository hosted runners as free, subject to platform limits and policy. Its terms restrict hosted-runner activity to production, testing, deployment, or publication of the software project associated with the repository, and prohibit disproportionate server burden. This workflow is specifically a software integration/regression test for the production-pipeline code in this repository. It is not a general-purpose creative render service. GitHub Actions is not approved here for The Seedkeeper's final creative film rendering.

Runner: `ubuntu-24.04` x64 standard public runner; record actual image, CPU, memory, disk, OS, and runtime details. No GPU. The runner label is mutable, so exact tool binaries and versions are separately pinned.

## Toolchain pins and verification

- **BART:** exact consumer branch commit above; assert `INSTALLATION-PIN.json` identifies upstream commit `e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb`. Python package version `0.0.3`, no runtime dependencies; install from the checked-out source. Its `pyproject.toml` requires Python `>=3.11` and setuptools `>=77.0.3,<85`.
- **Python:** `3.12.16`, installed using `actions/setup-python` v6 pinned to commit `ece7cb06caefa5fff74198d8649806c4678c61a1`. BART upstream CI exercises Python 3.11 and 3.12. Record exact interpreter, pip, and setuptools versions.
- **Blender:** `5.2.5` Linux x64 archive; SHA-256 `6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204`, matching the pinned BART upstream CI matrix. BART runtime gate accepts stable 5.2 LTS at `5.2.3` or later. Download and hash-check before use.
- **FFmpeg:** official `9.1` source release, PGP signature verified against official FFmpeg release key fingerprint `FCF986EA15E6E293A5644F10B4322F04D67658D8`. Build a minimal local CLI with `--disable-gpl`, `--disable-nonfree`, no external libraries, and only the required PNG/MPEG-4/MP4 components. Use FFmpeg's native `mpeg4` encoder for this test. Record source SHA-256 and full configure string. No FFmpeg binary is redistributed. H.264/libx264 is deliberately excluded from G1 to avoid a GPL codec dependency; final-film codec is not decided.
- **GitHub Actions:** checkout v6 `d23441a48e516b6c34aea4fa41551a30e30af803`; setup-python v6 `ece7cb06caefa5fff74198d8649806c4678c61a1`; upload-artifact v6 `b7c566a772e6b6bfb58ed0dc250532a479d7789f`; download-artifact v6 `018cc2cf5baa6db3ef3c5f8a56943fffe632ef53`.

If any pinned archive, signature, source pin, or required encoder is unavailable or mismatched, stop. Do not silently substitute.

## Test fixture and output

- BART creates one cube with nominal edge length 1.0 unit as STL. Preserve its original SHA-256. Inspect the source, perform a separate bounded repair candidate (which may legitimately be a no-op), inspect the candidate, and convert the accepted candidate to BLEND. Never overwrite the original.
- Independently load the BLEND in Blender and verify the imported cube geometry and dimensions before adding scene elements. BART's geometry receipt is not treated as independent destination validation.
- Blender creates a matte cube, neutral floor, one area light, one fixed camera, and a simple world. No external art, textures, simulation, rig, dialogue, audio, or visual effects.
- CPU Cycles, 16 samples, seed 123, no denoising, no adaptive sampling, no motion blur. Fixed color management.
- Animate Z rotation from 0° at frame 1 to 90° at frame 24 with linear interpolation.
- Exactly 24 frames, 640×360, 24 FPS, PNG RGB 8-bit, no alpha; exactly 1 second. Benchmark frames 1, 12, and 24 are part of the 24-frame output.
- Encode MP4 using FFmpeg native MPEG-4 Part 2, `yuv420p`, 24 FPS, no audio. This is a G1 test profile only.

## Recovery and clean reproduction

1. Render all frames 1–24 and record each frame's SHA-256.
2. Delete only disposable frames 5, 12, and 19; regenerate exactly those frames from the same saved scene.
3. Verify the other 21 frame hashes remain unchanged and all 24 final frames decode.
4. Modify a copy of the input manifest's resolution without updating its fingerprint and prove the validator rejects it before assembly.
5. A second sequential job on a fresh hosted runner rechecks out the same exact BART and pipeline revisions, installs the same pinned Python and Blender, recreates the asset and scene from source, renders all 24 frames, and compares decoded RGB values against the primary job's temporary reference artifact. No primary output frames or scene cache may be reused as reproduction inputs.
6. Proposed image tolerance: mean absolute RGB channel difference ≤1/255 and at least 99% of channel values differ by ≤3/255. No threshold relaxation without owner approval.
7. Verify FFmpeg/FFprobe metadata: MP4, MPEG-4 Part 2, 640×360, 24 FPS, 24 frames, 1.0-second duration, no audio; perform a complete decode check.

## Bounded resource budget

- One workflow concurrency group; two jobs run sequentially; each job timeout 30 minutes.
- Maximum 120 aggregate runner minutes across the initial workflow, the first owner-authorized rerun, and the one additional remediation execution authorized on 2026-12-16. No automatic retries.
- Exactly one additional workflow execution is authorized by the owner on 2026-12-16 to validate the BART import-path correction and, only if BART passes, the Blender/FFmpeg pipeline and clean reproduction. This is the third and final currently authorized workflow execution. The primary and clean-reproduction jobs are sequential stages of this one execution, not separate retries. Any further execution requires new explicit owner authorization.
- One render process at a time; CPU only. Maximum 60 frame outputs per workflow execution (24 initial + 3 recovery + 24 clean reproduction = 51).
- Preflight at least 5 GiB free disk after setup; peak RSS target ≤4 GiB; measured render time target ≤20 seconds per frame. Stop if projected budget is exceeded.
- Temporary workflow artifact ≤50 MiB; seven-day retention. Do not commit frame caches or binaries.
- If the zero-cost boundary or platform policy cannot be confirmed, stop.

## Acceptance criteria

| ID | Pass evidence |
|---|---|
| G1-AC01 | Exact owner-authorized branch, baseline, and scope; platform/rights preflight |
| G1-AC02 | Pinned BART, Python, Blender, FFmpeg source and action revisions verified |
| G1-AC03 | Actual BART cube creation succeeds; original preserved |
| G1-AC04 | BART inspect/repair receipts and before/after comparison; no false improvement claim |
| G1-AC05 | Independent Blender geometry and dimensions validation succeeds |
| G1-AC06 | Native scene and 24-frame rotation animation inspected; 0°/90° keyframes and linear interpolation verified |
| G1-AC07 | Time, memory, and disk measurements within budget |
| G1-AC08 | Exactly 24 valid 640×360 RGB 8-bit PNG frames |
| G1-AC09 | Per-frame hashes and canonical input fingerprint recorded |
| G1-AC10 | Exactly frames 5, 12, 19 selectively regenerated; 21 retained hashes unchanged |
| G1-AC11 | Intentionally mismatched manifest fingerprint rejected |
| G1-AC12 | FFmpeg MP4 assembly completes with pinned no-GPL test build |
| G1-AC13 | FFprobe metadata and full decode checks pass |
| G1-AC14 | Actual test playback and representative frames reviewed; no false artistic acceptance claim |
| G1-AC15 | Fresh sequential runner reproduction meets declared RGB tolerance |
| G1-AC16 | Durable source, manifests, run receipts, and summary evidence preserved; temporary artifact expires |
| G1-AC17 | Producer checks, structured validation, and same-agent adversarial audit completed |
| G1-AC18 | No unauthorized writes, spending, external changes, scope expansion, merge, or publication |

All criteria begin as NOT TESTED. A workflow success is not a final acceptance until the artifact and logs are inspected. Stop at G1 acceptance review. No G2 film render, main merge, public release, or branch lifecycle change.


## FFmpeg 9.1 result and unresolved build boundary (2026-12-16)

Workflow #49907081410 verified the official FFmpeg 9.1 source signature and completed compilation/installation, but failed in the post-build LGPL text guard. FFmpeg 9.1's upstream `show_license()` emits the phrase `GNU Lesser General Public` followed by a newline and then `License`; the current contiguous-string grep therefore fails even for the expected LGPL build. This is a validation-script defect.

A separate configuration warning is substantive: `png_decoder` was disabled because `inflate_wrapper` was unsatisfied. Upstream FFmpeg n9.1 declares `inflate_wrapper_deps="zlib"` and `png_decoder_select="inflate_wrapper"`. Enabling zlib would change the approved no-external-library boundary. A proposed alternative that preserves that boundary is to convert the already validated PNG frames to lossless PPM intermediates using Python's standard library, then enable FFmpeg's built-in PPM decoder for image2 input. This alternative is not implemented or approved. The existing PNG outputs remain the authoritative frame artifacts.

No rendering, encoding, or clean reproduction occurred. Do not mark FFmpeg or G1 passed. Further code changes or workflow execution require fresh owner approval.
