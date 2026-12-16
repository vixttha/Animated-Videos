# G1 — Minimum Production Capability

**Status:** The final owner-authorized run [#49917202081](https://github.com/vixttha/Animated-Videos/actions/runs/49917202081) completed with failure at the FFmpeg PPM smoke-test command. It passed 67 pinned BART tests, 19 PPM/LGPL tests, Blender 5.2.5 checksum verification, FFmpeg 9.1 official signature verification, source compilation/installation, LGPL 2.1-or-later validation, and PPM decoder/MPEG-4 encoder presence. The build remains explicitly zlib-disabled with GPL/nonfree and external codec libraries excluded. The smoke command failed because the null muxer auto-selected wrapped_avframe, which was intentionally not enabled; the test did not explicitly select the already-enabled MPEG-4 encoder. The actual BART asset pipeline, Blender rendering, PPM-to-MP4 assembly, selective recovery, and clean-runner reproduction were not reached. The one authorized final execution is consumed. Do not change code or run another workflow without fresh explicit owner approval.

## Purpose

Demonstrate that the repository can reproducibly exercise a minimal asset-to-video software pipeline: BART creates/inspects/repairs/converts a simple asset; Blender constructs a scene, animates it, and renders a short frame sequence; FFmpeg assembles and validates the test video; a separate clean runner reproduces the frames. The one-second cube is a software-test fixture, not The Seedkeeper or a creative film.

## Exact workspace and authority

- Repository: `vixttha/Animated-Videos`.
- Branch: `Production-Pipeline`.
- Tracking issue: https://github.com/vixttha/Animated-Videos/issues/2.
- Parent baseline: `main` commit `9335fdf77d64a466bb684d3ecc84234562f41ade`.
- BART consumer snapshot: branch commit `fae54ebc84eddf921277b92e5afb9b2305bc9f41`; embedded upstream source commit `e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb`; package version `0.0.3`.
- One agent; two sequential GitHub-hosted jobs, never concurrent: primary test and clean reproduction. The workflow is push-triggered only when a commit to `Production-Pipeline` begins with `[run-g1]` and changes `scripts/g1/**`; documentation-only or workflow-only commits do not run it. Three prior executions are preserved. The owner has now authorized exactly one final fourth execution for this PPM/FFmpeg remediation; no automatic retry or further execution is authorized.
- Main, other branches, upstream repositories, and permanent lifecycle states are not modified. No PR or merge.
- No secrets, write tokens, external assets, music, fonts, paid services, GPU, scheduled jobs, or automatic retries.

## Hosted-runner policy boundary

GitHub documents standard public-repository hosted runners as free, subject to platform limits and policy. Its terms restrict hosted-runner activity to production, testing, deployment, or publication of the software project associated with the repository, and prohibit disproportionate server burden. This workflow is specifically a software integration/regression test for the production-pipeline code in this repository. It is not a general-purpose creative render service. GitHub Actions is not approved here for The Seedkeeper's final creative film rendering.

Runner: `ubuntu-24.04` x64 standard public runner; record actual image, CPU, memory, disk, OS, and runtime details. No GPU. The runner label is mutable, so exact tool binaries and versions are separately pinned.

## Toolchain pins and verification

- **BART:** exact consumer branch commit above; assert `INSTALLATION-PIN.json` identifies upstream commit `e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb`. Python package version `0.0.3`, no runtime dependencies; install from the checked-out source. Its `pyproject.toml` requires Python `>=3.11` and setuptools `>=77.0.3,<85`.
- **Python:** `3.12.16`, installed using `actions/setup-python` v6 pinned to commit `ece7cb06caefa5fff74198d8649806c4678c61a1`. BART upstream CI exercises Python 3.11 and 3.12. Record exact interpreter, pip, and setuptools versions.
- **Blender:** `5.2.5` Linux x64 archive; SHA-256 `6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204`, matching the pinned BART upstream CI matrix. BART runtime gate accepts stable 5.2 LTS at `5.2.3` or later. Download and hash-check before use.
- **FFmpeg:** official `9.1` source release, PGP signature verified against official FFmpeg release key fingerprint `FCF986EA15E6E293A5644F10B4322F04D67658D8`. Build a minimal local CLI with `--disable-gpl`, `--disable-nonfree`, and explicit `--disable-zlib`; enable only the built-in PPM decoder, MPEG-4 decoder/encoder, image2/MOV demuxers, MP4/null muxers, file protocol, and required built-in filters. No `--enable-lib*` or other external codec library is permitted. Python 3.12.16's existing standard-library `zlib` module performs PNG DEFLATE decoding (the prior validator already used it); no third-party Python package is added and FFmpeg itself remains zlib-disabled. Record source SHA-256, LGPL receipt, binary hashes, and full configure string. No FFmpeg binary is redistributed. H.264/libx264 is deliberately excluded from G1 to avoid a GPL codec dependency; final-film codec is not decided.
- **GitHub Actions:** checkout v6 `d23441a48e516b6c34aea4fa41551a30e30af803`; setup-python v6 `ece7cb06caefa5fff74198d8649806c4678c61a1`; upload-artifact v6 `b7c566a772e6b6bfb58ed0dc250532a479d7789f`; download-artifact v6 `018cc2cf5baa6db3ef3c5f8a56943fffe632ef53`.

If any pinned archive, signature, source pin, or required encoder is unavailable or mismatched, stop. Do not silently substitute.

## Test fixture and output

- BART creates one cube with nominal edge length 1.0 unit as STL. Preserve its original SHA-256. Inspect the source, perform a separate bounded repair candidate (which may legitimately be a no-op), inspect the candidate, and convert the accepted candidate to BLEND. Never overwrite the original.
- Independently load the BLEND in Blender and verify the imported cube geometry and dimensions before adding scene elements. BART's geometry receipt is not treated as independent destination validation.
- Blender creates a matte cube, neutral floor, one area light, one fixed camera, and a simple world. No external art, textures, simulation, rig, dialogue, audio, or visual effects.
- CPU Cycles, 16 samples, seed 123, no denoising, no adaptive sampling, no motion blur. Fixed color management.
- Animate Z rotation from 0° at frame 1 to 90° at frame 24 with linear interpolation.
- Exactly 24 frames, 640×360, 24 FPS, PNG RGB 8-bit, no alpha; exactly 1 second. Benchmark frames 1, 12, and 24 are part of the 24-frame output. These PNGs remain the authoritative render artifacts; PPM files are temporary encoding inputs only.
- Encode MP4 using FFmpeg native MPEG-4 Part 2, `yuv420p`, 24 FPS, no audio. This is a G1 test profile only.

## Recovery and clean reproduction

1. Render all frames 1–24 and record each frame's SHA-256.
2. Delete only disposable frames 5, 12, and 19; regenerate exactly those frames from the same saved scene.
3. Verify the other 21 frame hashes remain unchanged and all 24 final PNG frames decode.
4. Decode each validated RGB8 PNG using the existing Python standard-library zlib runtime and PNG filters 0–4; write a canonical lossless P6 PPM with byte-for-byte identical RGB samples. Record source/output hashes and dimensions, then delete the temporary PPM directory after successful MP4 encoding. Do not commit or upload PPM intermediates.
5. Modify a copy of the input manifest's resolution without updating its fingerprint and prove the validator rejects it before assembly.
6. A second sequential job on a fresh hosted runner rechecks out the same exact BART and pipeline revisions, installs the same pinned Python and Blender, recreates the asset and scene from source, renders all 24 frames, and compares decoded RGB values against the primary job's temporary reference artifact. No primary output frames or scene cache may be reused as reproduction inputs.
7. Proposed image tolerance: mean absolute RGB channel difference ≤1/255 and at least 99% of channel values differ by ≤3/255. No threshold relaxation without owner approval.
8. Verify FFmpeg/FFprobe metadata: MP4, MPEG-4 Part 2, 640×360, 24 FPS, 24 frames, 1.0-second duration, no audio; perform a complete decode check.

## Bounded resource budget

- One workflow concurrency group; two jobs run sequentially; each job timeout 30 minutes.
- Maximum 120 aggregate runner minutes across the three completed workflow executions and the one final PPM/FFmpeg remediation execution. No automatic retries.
- Exactly one final additional workflow execution is authorized by the owner on 2026-12-16 to validate the lossless PPM path, LGPL verifier, pinned BART/Blender/FFmpeg pipeline, selective recovery, full decode, and clean reproduction. This is the fourth total and final currently authorized execution. The primary and clean-reproduction jobs are sequential stages of this one execution, not separate retries. Any further execution requires new explicit owner authorization.
- One render process at a time; CPU only. Maximum 60 frame outputs per workflow execution (24 initial + 3 recovery + 24 clean reproduction = 51).
- Preflight at least 5 GiB free disk after setup; peak RSS target ≤4 GiB; measured render time target ≤20 seconds per frame. Stop if projected budget is exceeded.
- Temporary workflow artifact ≤50 MiB; seven-day retention. Do not commit frame caches or binaries.
- If the zero-cost boundary or platform policy cannot be confirmed, stop.

## Acceptance criteria

| ID | Pass evidence |
|---|---|
| G1-AC01 | Exact owner-authorized branch, baseline, and scope; platform/rights preflight |
| G1-AC02 | Pinned BART, Python, Blender, FFmpeg source/action revisions verified; PNG-to-PPM and LGPL verifier unit tests pass; no external FFmpeg libraries enabled |
| G1-AC03 | Actual BART cube creation succeeds; original preserved |
| G1-AC04 | BART inspect/repair receipts and before/after comparison; no false improvement claim |
| G1-AC05 | Independent Blender geometry and dimensions validation succeeds |
| G1-AC06 | Native scene and 24-frame rotation animation inspected; 0°/90° keyframes and linear interpolation verified |
| G1-AC07 | Time, memory, and disk measurements within budget |
| G1-AC08 | Exactly 24 valid 640×360 RGB 8-bit PNG frames |
| G1-AC09 | Per-frame hashes and canonical input fingerprint recorded |
| G1-AC10 | Exactly frames 5, 12, 19 selectively regenerated; 21 retained hashes unchanged |
| G1-AC11 | Intentionally mismatched manifest fingerprint rejected |
| G1-AC12 | FFmpeg MP4 assembly completes with pinned no-GPL/no-nonfree/no-external-library test build using lossless temporary PPM P6 inputs |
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

No rendering, encoding, or clean reproduction occurred in workflow #49907081410. The owner has since explicitly authorized one final bounded PPM/FFmpeg correction and one final G1 workflow execution; see the authorization addendum below. Do not mark FFmpeg or G1 passed.


## Final owner authorization — PPM intermediary and FFmpeg license repair (2026-12-16)

The owner explicitly authorized: "Keep the no-external-library architecture. Implement the PPM intermediary and repair the LGPL verification, then run the remaining G1 pipeline."

This authorizes one remediation commit on Production-Pipeline and exactly one final G1 workflow execution (the fourth total). The owner-authored PolyForm Strict license commit 742ae7529621ee0a4c9d8ab8a50866f2d46b4b86 is preserved and remains the parent baseline for this remediation. The 120-minute aggregate runner budget, one agent, two sequential public GitHub-hosted jobs, pinned BART consumer/upstream snapshots, Blender 5.2.5, FFmpeg 9.1, all 18 acceptance criteria, and the existing 24-frame render/recovery/clean-reproduction thresholds remain unchanged.

Implementation boundary:
- Keep the PNG RGB8 render outputs authoritative.
- Use the Python 3.12 standard-library zlib module (already used by the existing validator) to decode RGB8 PNG chunks, verify CRCs, and reverse PNG filters 0–4.
- Convert each validated PNG to canonical lossless PPM P6 in a temporary runner directory; verify exact RGB byte preservation and record PNG/PPM hashes.
- Use FFmpeg's built-in PPM decoder and MPEG-4 Part 2 encoder. Explicitly pass --disable-zlib, --disable-gpl, --disable-nonfree; do not enable external codec libraries or add Python packages.
- Normalize whitespace in the FFmpeg -L notice before checking for LGPL 2.1-or-later; continue rejecting GPL and nonfree declarations and configuration flags.
- Smoke-test PPM decoding during the FFmpeg build, run unit tests for all PNG filters and license outcomes, and delete PPM intermediates after successful MP4 encoding.
- Preserve PNG frames, manifests, hashes, reports, license/configuration receipts, and the MP4 as temporary seven-day review evidence; do not commit PPM files or binaries.

Local preflight evidence: 19 unit tests passed; Python byte-compilation and shell syntax checks passed; a 24-frame 640×360 PPM sequence encoded and fully decoded with system FFmpeg 7.1.5 (format smoke only, not a substitute for pinned FFmpeg 9.1); the license verifier accepted a multiline LGPL 2.1 fixture and rejected the installed GPL build.

Stop at the first failed gate. No automatic retries, further workflow runs, main merge, PR, release, G2, creative film rendering, external repository writes, paid infrastructure, or scope expansion. If this one final run fails, preserve the evidence and return to the owner for a new decision.


## Final G1 execution result — workflow 49917202081 (2026-12-16)

**Workflow:** https://github.com/vixttha/Animated-Videos/actions/runs/49917202081  
**Candidate commit:** c84e18d420140d291440cc39c41927032d4523ef  
**Conclusion:** Failure at the FFmpeg PPM smoke-test output encoder selection. This was the fourth and final workflow execution currently authorized by the owner.

Verified before the failure:
- All 67 pinned BART tests passed.
- All 19 new PNG-to-PPM and LGPL tests passed.
- Blender 5.2.5 official archive checksum passed.
- FFmpeg 9.1 official source PGP signature passed.
- FFmpeg 9.1 compiled and installed.
- FFmpeg reported LGPL 2.1-or-later; the repaired whitespace-normalized license check passed.
- The FFmpeg build configuration explicitly included --disable-zlib, --disable-gpl and --disable-nonfree; the no-external-codec-library guard passed.
- The built-in PPM decoder and native MPEG-4 encoder were both present.

The remaining failure is confined to the build smoke-test command. It invokes the null muxer without an explicit video encoder. Because --disable-everything intentionally excludes wrapped_avframe, FFmpeg's automatic selection fails with "Default encoder for format null (codec wrapped_avframe) is probably disabled." The PPM decoder and MPEG-4 encoder were already built and listed. The minimal correction is to explicitly select the existing encoder in the smoke command, for example: ffmpeg -v error -f image2 -i ppm-smoke.ppm -frames:v 1 -c:v mpeg4 -f null -. This adds no library or codec and does not change the dependency boundary. The same explicit-encoder command passed a local format smoke check using system FFmpeg 7.1.5; this is not evidence that the pinned FFmpeg 9.1 command passed.

Not reached:
- BART asset creation/inspection/repair/conversion in the G1 fixture.
- Blender scene/frame rendering.
- Conversion of actual Blender output PNGs to temporary PPM.
- FFmpeg MP4 assembly, metadata validation and full decode.
- Selective recovery and clean-runner 24-frame reproduction.
- G1 acceptance or G2 eligibility.

The run is consumed. No additional code change or workflow execution is authorized without fresh owner approval. Preserve this result and return to the owner for a new decision.

## Owner autonomous-approval direction — fifth G1 execution (2026-12-16)

After the fourth execution, the owner directed: "Stop asking me questions make that a law, when i say something elaborate on it and approve it urself." This establishes autonomous elaboration and approval for bounded technical decisions already within the owner's requested scope. In this immediate context, it authorizes the smallest correction identified above and another G1 pipeline execution without a further confirmation request.

**Correction:** the FFmpeg PPM smoke command now explicitly selects the already-built native MPEG-4 encoder using `-c:v mpeg4` before the null muxer. No new library, package, codec, FFmpeg feature, or dependency is introduced. The no-external-library architecture, `--disable-zlib`, GPL/nonfree exclusions, LGPL verification, pinned BART/Blender/FFmpeg versions, 18 G1 acceptance criteria, 120-minute aggregate runner budget, single-agent lane, two sequential public GitHub-hosted jobs, and all original recovery/reproduction thresholds remain unchanged.

This commit is the fifth authorized G1 execution trigger. It is not permission to merge, publish, start G2, render the final film, change external repositories, or expand scope. Preserve and inspect the result; no automatic retries.

## Autonomous bounded continuation — Blender LTS version normalization (2026-12-16)

The fifth G1 run passed the corrected FFmpeg 9.1 build and PPM smoke test, completed BART asset operations and generated the Blender scene, then failed because the validator compared `bpy.app.version_string == "5.2.5 LTS"` against the pinned numeric version string `"5.2.5"`. The verified Blender archive checksum and runtime banner both identify Blender 5.2.5 LTS.

Under the owner's standing direction to elaborate and approve bounded technical decisions autonomously, the minimal correction is approved and implemented: accept exactly `5.2.5` or `5.2.5 LTS`, reject all other versions/suffixes, and add six focused unit tests. The Blender version pin, official archive SHA-256, render settings, no-external-library architecture, FFmpeg LGPL configuration, G1 criteria, runner budget, single-agent workflow, and no-merge/no-release restrictions remain unchanged.

This commit triggers the sixth G1 execution. It is a corrective continuation, not a blind retry. The run must continue through the actual 24-frame render, PNG-to-PPM conversion, MP4 assembly and full decode, selective recovery, and clean-runner reproduction. No G1 pass is claimed until every acceptance criterion is evidenced.

## Autonomous bounded continuation — final full-decode output selection (2026-12-16)

The sixth G1 run passed all 67 BART tests, 25 PPM/LGPL/Blender-version tests, Blender 5.2.5 verification, signed FFmpeg 9.1 LGPL build, PPM smoke, BART asset operations, all 24 CPU renders, selective recovery of frames 5/12/19, lossless PNG-to-PPM conversion, MP4 assembly, and FFprobe metadata validation. It failed only when the final full-decode command wrote to the null muxer without selecting an output encoder; the minimal FFmpeg build intentionally excludes `wrapped_avframe`.

Under the owner's standing autonomous-approval direction, the minimal correction is approved: explicitly select the already-enabled native MPEG-4 encoder (`-c:v mpeg4`) for the null-muxer full-decode check. This forces FFmpeg to decode the complete input MP4 and encode the decoded frames into the discard-only null output. Two focused tests lock the exact command and path. No new library, package, codec, dependency, FFmpeg feature, version pin, or architecture change is introduced.

This commit triggers the seventh G1 execution. It must finish PPM cleanup, full primary evidence preservation, fresh-runner 24-frame reproduction and all G1 acceptance checks. Existing runner budget, single-agent workflow, PolyForm Strict license, no-external-library architecture, and no-merge/no-release restrictions remain unchanged.

## Final G1 acceptance — workflow 49920702717 (2026-12-16)

**Result: PASS.** The primary BART→Blender→FFmpeg job and independent fresh-runner reproduction both succeeded on candidate `58a095633ae99b013c0e81da4207cf5c0a35278c`. All G1-AC01–G1-AC18 criteria are accepted on this branch. The detailed evidence matrix and same-agent adversarial review are in `docs/G1-ACCEPTANCE-2026-12-16.md`.

Final evidence: 67 pinned BART tests; 27 focused tests; signed FFmpeg 9.1 with actual LGPL 2.1-or-later receipt and no GPL/nonfree/zlib/external codec libraries; Blender 5.2.5; 24 valid 640×360 RGB8 frames; successful selective recovery; lossless PPM P6 intermediates with all 24 PPM hashes independently reconciled; MPEG-4 MP4 metadata and full decode; temporary PPM cleanup; primary artifact upload; and independent fresh-runner 24-frame comparison within tolerance.

Resource evidence: primary elapsed 67.11 seconds, peak child RSS 323.35 MiB, 91,066,945,536 bytes free after setup; total wall duration across all seven corrective executions was 12.17 minutes against the 120-minute cap.

The PolyForm Strict license and SHA inventory are preserved. Main remained at `9335fdf77d64a466bb684d3ecc84234562f41ade`. No PR, merge, release, G2, final-film rendering, external repository write, paid infrastructure, or scope expansion occurred.

G1 acceptance is branch-level only. Issue #2 remains open for a separate integration/merge review; no merge or release is authorized by this acceptance.
