# Final G1 PPM/FFmpeg remediation authorization — 2026-12-16

The owner explicitly authorized: "Keep the no-external-library architecture. Implement the PPM intermediary and repair the LGPL verification, then run the remaining G1 pipeline."

## Exact authorization

- Repository: vixttha/Animated-Videos
- Branch: Production-Pipeline
- Baseline: 742ae7529621ee0a4c9d8ab8a50866f2d46b4b86 (owner-authored PolyForm Strict licensing commit preserved)
- Prior failed G1 run: https://github.com/vixttha/Animated-Videos/actions/runs/49907081410
- Pinned BART consumer snapshot: fae54ebc84eddf921277b92e5afb9b2305bc9f41
- Pinned BART upstream source: e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb
- Pinned Blender: 5.2.5, official archive SHA-256 already recorded in G1 scope
- Pinned FFmpeg: official 9.1 source release, PGP key fingerprint FCF986EA15E6E293A5644F10B4322F04D67658D8
- Software license: preserve LICENSE.md, PolyForm Strict 1.0.0, and its scope limitation to original pipeline software.

This authorizes one remediation commit and exactly one final G1 workflow execution (the fourth total). The primary and clean-reproduction jobs are sequential stages of that single execution.

## Root cause

Workflow #49907081410 passed all 67 pinned BART tests and Blender archive verification, and verified/compiled/installed signed FFmpeg 9.1. It failed because:
1. The LGPL 2.1 notice from FFmpeg -L splits "GNU Lesser General Public" and "License" across lines, while the existing check searches for a single contiguous phrase.
2. The minimal no-external-library FFmpeg configuration omitted zlib, so FFmpeg correctly disabled its PNG decoder. Enabling zlib would violate the approved dependency boundary.

## Authorized implementation

1. Keep all 24 Blender PNG RGB8 outputs as the authoritative render artifacts.
2. Use Python 3.12's existing standard-library zlib module to decode PNG DEFLATE streams, verify chunk CRCs and reverse PNG filters 0–4. The existing G1 validator already uses this standard-library module; no third-party Python package is added.
3. Convert each validated PNG into a canonical binary PPM P6 intermediate. Verify exact RGB byte preservation, dimensions, and PNG/PPM SHA-256 values.
4. Keep PPM files in a temporary runner directory only. Delete them after successful MP4 encoding. Do not commit or upload PPM intermediates.
5. Build FFmpeg 9.1 with --disable-zlib, --disable-gpl, --disable-nonfree and no external codec libraries. Enable only the built-in PPM decoder, MPEG-4 decoder/encoder, image2/MOV demuxers, MP4/null muxers, file protocol and required built-in filters.
6. Normalize whitespace/newlines in the FFmpeg -L output; require an LGPL 2.1-or-later declaration and continue rejecting GPL/nonfree declarations.
7. Add a build-time PPM decode smoke test and automated tests for PNG filters 0–4, malformed PNG/profile/CRC handling, exact PPM output, multiline LGPL acceptance, and GPL/nonfree rejection.
8. Use PPM inputs for the existing 24-frame MPEG-4 Part 2 MP4 pipeline. Preserve all existing metadata/full-decode, selective-recovery, fingerprint, visual-tolerance and clean-runner criteria.

## Local preflight completed

- 19 unit tests passed.
- Python byte-compilation passed.
- Bash syntax validation passed.
- A 24-frame 640×360 PPM P6 sequence encoded to a 24-frame, one-second MPEG-4 Part 2 MP4 and passed full decode using system FFmpeg 7.1.5. This is a PPM format smoke test only, not evidence for the pinned FFmpeg 9.1 build.
- The LGPL verifier accepted a multiline LGPL 2.1 fixture and rejected the locally installed GPL build.

## Execution boundary

- One agent and one continuous lane.
- One remediation commit on Production-Pipeline, followed by one final G1 workflow execution.
- Standard public GitHub-hosted Ubuntu 24.04 x64 runners only; CPU only; no secrets, paid infrastructure, external repository writes, new Python packages, or additional FFmpeg codec libraries.
- Preserve the 120-minute aggregate runner budget, existing BART/Blender/FFmpeg pins, all 18 acceptance criteria, all recovery thresholds and the sequential clean-runner reproduction.
- Stop at the first failed gate. No automatic retries and no further workflow execution without new explicit owner authorization.
- No main merge, PR, release, G2, final creative film rendering, publication, or scope expansion.

The PNG frames remain authoritative. A successful workflow is evidence only for the bounded G1 software pipeline and still requires artifact/log review before G1 acceptance.

## Owner autonomous-approval direction — bounded continuation (2026-12-16)

After the fourth execution, the owner directed that routine technical decisions be elaborated and approved autonomously rather than asking repeated confirmation questions. In this immediate context, that direction authorizes the exact minimal FFmpeg smoke-test correction (`-c:v mpeg4`) and one further G1 execution. All existing G1 scope, dependency, licensing, runner, evidence, and no-merge/no-release boundaries remain in force. No new library, package, or codec is introduced.

## Autonomous bounded continuation — Blender LTS version normalization (2026-12-16)

The fifth G1 run passed the corrected FFmpeg 9.1 build and PPM smoke test, completed BART asset operations and generated the Blender scene, then failed because the validator compared `bpy.app.version_string == "5.2.5 LTS"` against the pinned numeric version string `"5.2.5"`. The verified Blender archive checksum and runtime banner both identify Blender 5.2.5 LTS.

Under the owner's standing direction to elaborate and approve bounded technical decisions autonomously, the minimal correction is approved and implemented: accept exactly `5.2.5` or `5.2.5 LTS`, reject all other versions/suffixes, and add six focused unit tests. The Blender version pin, official archive SHA-256, render settings, no-external-library architecture, FFmpeg LGPL configuration, G1 criteria, runner budget, single-agent workflow, and no-merge/no-release restrictions remain unchanged.

This commit triggers the sixth G1 execution. It is a corrective continuation, not a blind retry. The run must continue through the actual 24-frame render, PNG-to-PPM conversion, MP4 assembly and full decode, selective recovery, and clean-runner reproduction. No G1 pass is claimed until every acceptance criterion is evidenced.

## Autonomous bounded continuation — final full-decode output selection (2026-12-16)

The sixth G1 run passed all 67 BART tests, 25 PPM/LGPL/Blender-version tests, Blender 5.2.5 verification, signed FFmpeg 9.1 LGPL build, PPM smoke, BART asset operations, all 24 CPU renders, selective recovery of frames 5/12/19, lossless PNG-to-PPM conversion, MP4 assembly, and FFprobe metadata validation. It failed only when the final full-decode command wrote to the null muxer without selecting an output encoder; the minimal FFmpeg build intentionally excludes `wrapped_avframe`.

Under the owner's standing autonomous-approval direction, the minimal correction is approved: explicitly select the already-enabled native MPEG-4 encoder (`-c:v mpeg4`) for the null-muxer full-decode check. This forces FFmpeg to decode the complete input MP4 and encode the decoded frames into the discard-only null output. Two focused tests lock the exact command and path. No new library, package, codec, dependency, FFmpeg feature, version pin, or architecture change is introduced.

This commit triggers the seventh G1 execution. It must finish PPM cleanup, full primary evidence preservation, fresh-runner 24-frame reproduction and all G1 acceptance checks. Existing runner budget, single-agent workflow, PolyForm Strict license, no-external-library architecture, and no-merge/no-release restrictions remain unchanged.

## G1 closure — 2026-12-16

The seventh execution succeeded. The owner-directed autonomous corrections resolved the PPM smoke encoder, Blender LTS version normalization, and final null-muxer full-decode encoder selection without adding any dependency or changing the no-external-library architecture. All 18 G1 acceptance criteria passed; see `docs/G1-ACCEPTANCE-2026-12-16.md`. Acceptance is branch-level only. No merge, release, G2, or final-film rendering is authorized.
