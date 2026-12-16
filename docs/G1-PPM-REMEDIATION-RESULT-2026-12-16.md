# Final G1 PPM/FFmpeg remediation result — 2026-12-16

## Execution

- Workflow: https://github.com/vixttha/Animated-Videos/actions/runs/49917202081
- Candidate commit: c84e18d420140d291440cc39c41927032d4523ef
- Parent: 742ae7529621ee0a4c9d8ab8a50866f2d46b4b86 (owner-authored PolyForm Strict license commit, preserved)
- Result: failed at the FFmpeg PPM smoke-test command. This was the fourth and final workflow execution currently authorized.

## Passed gates

| Gate | Result |
|---|---|
| Pinned BART consumer setup | PASS |
| Complete pinned BART test suite | PASS — 67 tests |
| New PPM/LGPL test suite | PASS — 19 tests |
| Blender 5.2.5 official archive SHA-256 | PASS |
| FFmpeg 9.1 official source PGP signature | PASS |
| FFmpeg 9.1 source compilation and install | PASS |
| FFmpeg LGPL 2.1-or-later verification | PASS |
| No-GPL/nonfree/zlib/external-library build guard | PASS |
| Built-in PPM decoder presence | PASS |
| Native MPEG-4 encoder presence | PASS |
| PPM smoke decode/encode command | FAIL — command output encoder selection |
| BART asset fixture operations | NOT REACHED |
| Blender scene and 24-frame render | NOT REACHED |
| Actual PNG-to-PPM conversion | NOT REACHED |
| MP4 assembly, metadata, full decode | NOT REACHED |
| Selective recovery | NOT REACHED |
| Clean-runner 24-frame reproduction | SKIPPED |

## Exact failure

The build smoke step ran the PPM input through the null muxer without specifying an encoder. FFmpeg's automatic encoder selection chose wrapped_avframe, but that encoder was intentionally not built because the minimal configuration uses --disable-everything and explicitly enables only the needed MPEG-4 encoder.

The log reports:

"Automatic encoder selection failed Default encoder for format null (codec wrapped_avframe) is probably disabled."

This is a smoke-test command defect, not evidence of a missing PPM decoder, a missing MPEG-4 encoder, or a license/dependency failure. Both the PPM decoder and MPEG-4 encoder were present. The FFmpeg build remained explicitly --disable-zlib, --disable-gpl and --disable-nonfree; the external codec library guard passed. The LGPL verifier accepted the actual FFmpeg 9.1 LGPL 2.1-or-later notice.

## Minimal proposed correction — not applied

Specify the already-enabled MPEG-4 encoder explicitly in the smoke command:

\`\`\`bash
"$PREFIX/bin/ffmpeg" -v error -f image2 -i "$WORK/ppm-smoke.ppm" -frames:v 1 -c:v mpeg4 -f null -
\`\`\`

This requires no new dependency, library, or codec. The equivalent explicit-encoder command passed a local PPM smoke check using system FFmpeg 7.1.5. That local check is not a substitute for running the pinned FFmpeg 9.1 build.

## Stop decision

The one final workflow execution authorized by the owner is consumed. Do not change code or start another workflow until the owner gives fresh explicit authorization. Preserve all existing acceptance criteria, the owner-authored PolyForm Strict license, no-external-library architecture, pinned BART/Blender/FFmpeg versions, and single-agent workflow.

No G1 pass is claimed. No merge, release, G2, final creative rendering, or publication is authorized.

## Owner direction and bounded continuation — 2026-12-16

The owner directed autonomous elaboration and approval of bounded technical decisions rather than repeated confirmation requests. For this specific failure, the owner instruction authorizes the exact one-line smoke-test correction and another G1 execution. The command now explicitly selects the already-enabled MPEG-4 encoder with `-c:v mpeg4`; no dependency or architecture change is made. The fifth G1 execution will determine whether the pipeline can proceed to actual BART asset processing, Blender rendering, PPM conversion, MP4 assembly/full decode, selective recovery, and clean-runner reproduction. No G1 pass is claimed before that evidence exists.

## Fifth G1 execution result — workflow 49919128087 (2026-12-16)

**Workflow:** https://github.com/vixttha/Animated-Videos/actions/runs/49919128087  
**Candidate commit:** 461b7a96e03b5f1d14e5e01dd534a51717e947df  
**Conclusion:** Failed at the Blender runtime-version comparison after successful BART asset operations and scene preparation.

Passed:
- 67 pinned BART tests and BART installation.
- 19 PNG-to-PPM/LGPL unit tests.
- Blender 5.2.5 official archive checksum.
- FFmpeg 9.1 official source signature, source compilation and installation.
- Actual FFmpeg 9.1 LGPL 2.1-or-later verification.
- No-GPL/nonfree/no-zlib/no-external-library configuration guard.
- Built-in PPM decoder and native MPEG-4 encoder presence.
- Corrected PPM smoke test using the explicit native MPEG-4 encoder.
- BART create, inspect, repair, inspect, original-source preservation, and STL-to-BLEND conversion completed before the failure.
- Blender prepared and saved the scene; the scene-generation script completed its geometry, animation keyframe, and interpolation validations.

Exact root cause: `prepare_scene.py` records `bpy.app.version_string`, which is the official value `5.2.5 LTS`. The outer validator compared that display string directly to `BLENDER_VERSION = "5.2.5"`, so it rejected the correctly pinned Blender 5.2.5 LTS executable after successful scene preparation. The archive checksum and runtime banner both confirm the intended 5.2.5 build; the version guard is too strict about the documented LTS suffix.

The bounded correction adds a version matcher that accepts exactly the expected numeric version, optionally followed by the official `LTS` suffix. It rejects different numeric versions, beta/other suffixes, malformed values, and empty strings. Six focused tests cover those cases. No Blender pin, checksum, rendering setting, or dependency is changed.

Not reached: 24-frame render, PNG-to-PPM conversion of rendered frames, MP4 assembly/metadata/full decode, selective recovery, and clean-runner reproduction. No G1 pass is claimed.

## Fifth-run failure analysis and sixth execution authorization — 2026-12-16

Workflow #49919128087 passed the pinned BART suite (67 tests), the 19 PPM/LGPL tests, Blender 5.2.5 archive verification, signed FFmpeg 9.1 source build, LGPL verification, no-external-library guard, PPM decoder presence, and the corrected explicit-MPEG-4 PPM smoke test. BART asset creation/inspection/repair/conversion completed and Blender scene preparation finished its geometry and animation checks.

The only failure was the outer version comparison: Blender's `bpy.app.version_string` is `5.2.5 LTS`, but the guard compared it literally with `5.2.5`. The official archive checksum and runtime banner confirm the pinned 5.2.5 LTS release. The correction accepts only the exact numeric pin with optional official `LTS` suffix and rejects other suffixes or version numbers. Six unit tests cover the acceptance/rejection cases.

The owner has directed autonomous approval of bounded technical decisions. This is the sixth G1 corrective execution, with no change to pinned dependencies, acceptance criteria, runner budget, or architecture. It must complete rendering, actual PPM conversion, MP4 validation/full decode, selective recovery, and fresh-runner reproduction. No G1 pass is claimed until all gates pass.

## Sixth G1 execution result — workflow 49919790983 (2026-12-16)

**Workflow:** https://github.com/vixttha/Animated-Videos/actions/runs/49919790983  
**Candidate commit:** 9a99cb35f1a7741b9c5eacfdfa9dcc9bb8de5515  
**Conclusion:** Failed at the final full-decode validation command, after all 24 renders, selective recovery, PPM conversion, MP4 assembly, and MP4 metadata checks succeeded.

Passed:
- 67 pinned BART tests.
- 25 focused PPM/LGPL/Blender-version tests, including exact acceptance of `5.2.5 LTS` and rejection of other versions/suffixes.
- Blender 5.2.5 archive SHA-256 and runtime version check.
- FFmpeg 9.1 signed source verification, build/install, LGPL 2.1-or-later check, and no-GPL/nonfree/no-zlib/no-external-library configuration.
- Built-in PPM decoder and native MPEG-4 encoder checks; explicit MPEG-4 PPM smoke test.
- BART asset creation, inspection, repair, original preservation, and conversion.
- Blender scene geometry and animation validation.
- All 24 CPU-rendered PNG frames (640×360).
- Selective recovery of frames 5, 12 and 19.
- PNG-to-PPM lossless conversion and MP4 assembly.
- FFprobe metadata validation for MPEG-4, 640×360, 24 FPS, 24 frames and one-second duration.

Failure: the final full-decode check again sent output to the null muxer without selecting an output encoder. The minimal build intentionally omits `wrapped_avframe`, so FFmpeg auto-selection failed. This is the same known null-muxer output-selection issue, now isolated to the final validation command. It does not indicate an input decoder, PPM conversion, MP4 assembly, or metadata failure.

Bounded correction: route the full-decode check through a small command builder that explicitly selects the already-enabled native MPEG-4 encoder (`-c:v mpeg4`) before `-f null`. This still fully decodes every input frame and re-encodes the decoded frames to the discard-only null muxer. It adds no codec, dependency, or library. Two unit tests lock the exact command shape and supplied video path.

Not yet reached: temporary PPM cleanup after successful full decode, primary evidence upload, clean-runner reproduction, and G1 acceptance. No G1 pass is claimed.

## Final G1 acceptance — workflow 49920702717 (2026-12-16)

**Result: PASS.** The primary BART→Blender→FFmpeg job and independent fresh-runner reproduction both succeeded on candidate `58a095633ae99b013c0e81da4207cf5c0a35278c`. All G1-AC01–G1-AC18 criteria are accepted on this branch. The detailed evidence matrix and same-agent adversarial review are in `docs/G1-ACCEPTANCE-2026-12-16.md`.

Final evidence: 67 pinned BART tests; 27 focused tests; signed FFmpeg 9.1 with actual LGPL 2.1-or-later receipt and no GPL/nonfree/zlib/external codec libraries; Blender 5.2.5; 24 valid 640×360 RGB8 frames; successful selective recovery; lossless PPM P6 intermediates with all 24 PPM hashes independently reconciled; MPEG-4 MP4 metadata and full decode; temporary PPM cleanup; primary artifact upload; and independent fresh-runner 24-frame comparison within tolerance.

Resource evidence: primary elapsed 67.11 seconds, peak child RSS 323.35 MiB, 91,066,945,536 bytes free after setup; total wall duration across all seven corrective executions was 12.17 minutes against the 120-minute cap.

The PolyForm Strict license and SHA inventory are preserved. Main remained at `9335fdf77d64a466bb684d3ecc84234562f41ade`. No PR, merge, release, G2, final-film rendering, external repository write, paid infrastructure, or scope expansion occurred.

G1 acceptance is branch-level only. Issue #2 remains open for a separate integration/merge review; no merge or release is authorized by this acceptance.
