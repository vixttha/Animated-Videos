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
