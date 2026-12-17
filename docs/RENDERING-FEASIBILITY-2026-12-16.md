# AV-0001 Rendering Feasibility — revised for V20 v0.0.0.2

## Result

**Technically feasible on free public GitHub-hosted standard runners, subject to the narrow software-project association and Actions service terms.** The previous conclusion that no compliant compute route existed was too restrictive because it treated all rendering as categorically disallowed.

## Verified route

Standard public GitHub-hosted `ubuntu-24.04`:
- 4 vCPU, 16 GB RAM, 14 GB SSD.
- Standard runner use is free for public repositories, subject to GitHub's service terms, concurrency limits, job-duration limits and abuse controls; this is not an unlimited-compute entitlement.
- No GPU; Blender Cycles CPU rendering is supported.
- GitHub Free supports up to 20 concurrent standard runner jobs; this project caps its matrix at 8.
- Each hosted job has a six-hour execution limit; this project caps jobs at 5.5 hours.
- Public Actions artifacts are accessible to repository readers and have a maximum 90-day retention; the project uploads creative content only as age-encrypted ciphertext.

## Terms boundary

GitHub's Additional Product Terms do not state a blanket ban on rendering. They prohibit GitHub-hosted runner activity unrelated to production, testing, deployment or publication of the associated software project, and separately say Actions may only be used to develop and test applications. The conservative scope here is therefore development/testing of Animolume Studio's own rendering application and pipeline, with AV-0001 serving as its first-party integration/acceptance-test workload. This is not a general authorization to use Actions as a standalone film-production service. No third-party/customer workload, unrelated work or disproportionate usage is permitted. This is an engineering interpretation, not a legal guarantee; GitHub's terms and any direction from GitHub control.

## Technical feasibility

- Blender 5.2.5 supports background CPU rendering.
- G1 already passed a 24-frame Cycles CPU render on a free public runner, with selective recovery and clean-runner reproduction.
- AV-0001 is 144 frames, 24 FPS, six seconds; preview 640×360 and final target 1920×1080.
- AV-0001 has now been benchmarked on an actual standard public runner. Cycles CPU at 640×360 averaged 3.0383 seconds across six sample frames; the measured estimate for all 144 preview frames is 437.508 seconds (about 7.3 minutes). At 1920×1080, Cycles CPU at 16 samples averaged 24.9302 seconds across three representative frames; the extrapolated full-film estimate is 3,589.944 seconds (about 59.8 minutes). The final-resolution estimate is sample-based, not a measured full render or runtime guarantee.
- The measured final-resolution plan estimates two balanced workers at about 1,793.6 seconds (29.9 minutes) each. The adaptive planner now accounts for both frame time and estimated artifact bytes, with a 240 MiB per-worker archive ceiling.
- Eevee Next was attempted but was unavailable in the headless runner (headless_runner_engine_error); Cycles CPU is the verified engine for this workload.
- Adaptive distribution uses measured per-frame times and a deterministic planner. It uses one runner when sufficient and a bounded matrix (maximum 8) when the measured workload justifies it.
- FFmpeg 9.1 remains pinned to the existing signed LGPL-only/no-external-library build. PNGs are converted losslessly to PPM P6 for the existing PPM decoder; native MPEG-4 Part 2 is used. No H.264/GPL codec library is introduced.

## Security feasibility

Public artifacts cannot be treated as private. Creative source and outputs are encrypted with age before artifact upload. The production workflow fails closed without the owner-controlled `ANIMO_OUTPUT_AGE_IDENTITY` Actions secret. Only sanitized metrics, hashes and ciphertext may be uploaded. CI uses disposable test identities only.

## Remaining constraints

- No GPU acceleration.
- The 1080p full-film estimate is extrapolated from only three representative frames; the complete 144-frame final render remains unverified.
- GitHub may restrict excessive public-runner use.
- Encrypted Actions artifacts are temporary and are not a permanent creative archive.
- The final artistic acceptance still requires review of actual preview playback; automated technical checks do not replace visual judgment.
- AV-LAW-001 remains unresolved.

## Actual benchmark evidence

The sanitized AV-0001 benchmark and fresh-runner reproduction are recorded in AV-0001-CPU-BENCHMARK-2026-12-17.md. The benchmark job and clean-runner comparison passed on run 49960181343; the overall workflow was marked failed because a later preview-finalizer job encountered an HTTP 403 while downloading Blender. That download issue is being addressed with an official Blender mirror fallback and a pinned SHA-256 check.

The clean-runner comparison passed all nine sample-frame perceptual comparisons with Hamming distance zero. The PNG file SHA-256 hashes were not byte-identical across runner hosts, so this is a perceptual reproduction result, not a claim of byte-for-byte deterministic output.

## Decision

Use Option C — Adaptive Rendering on standard free public runners. Keep G1 and v0.0.0.1 frozen. Implement v0.0.0.2 as a separate subsystem. Do not merge, release or upload plaintext creative assets.
