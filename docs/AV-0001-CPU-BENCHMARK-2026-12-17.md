# AV-0001 CPU Benchmark — 2026-12-17

**Status:** Real-runner benchmark and clean-runner sample reproduction passed. Full-film preview finalization and the full 1080p final render remain unverified.

## Provenance

- Repository: vixttha/Animolume-Studio
- Benchmark workflow run: https://github.com/vixttha/Animolume-Studio/actions/runs/49960181343
- Benchmark job: 153997905890 — passed
- Clean-runner reproduction job: 153998961227 — passed
- Benchmark report artifact: 17074765577 (sanitized; seven-day retention)
- Reproduction report artifact: 17073863502 (sanitized; seven-day retention)
- Candidate commit used for this measurement: 423e92964b5b81a698ecf8fc09eaeb56ff5452e0
- Scene specification fingerprint: 3ea43a41609f7b376fe71d5ab113600656c5d2ccae5b489e91d50e629640beb9
- Blender: 5.2.5 LTS
- Blender archive SHA-256: 6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204
- Runner: Ubuntu 24.04 standard public GitHub-hosted runner, x86_64, 4 vCPU, 15,701 MiB reported total memory.
- Creative files uploaded: **No**.

The overall benchmark workflow run is marked failed because the separate preview-finalizer job received HTTP 403 responses from the primary Blender download host before rendering began. The benchmark job itself and clean-runner reproduction job both passed. A follow-up implementation now tries Blender's official mirror first, falls back to the official download host, and verifies the exact archive SHA-256 before extraction.

## Measured CPU results

| Profile | Resolution | Engine | Samples | Frames sampled | Mean per-frame | Estimated 144-frame time |
|---|---:|---|---:|---:|---:|---:|
| Preview | 640×360 | Cycles CPU | 16 | 6 | 3.0383 s | 437.508 s (7.29 min) |
| Final | 1920×1080 | Cycles CPU | 16 | 3 | 24.9302 s | 3,589.944 s (59.83 min) |

Final-resolution sample frames were 72, 84 and 96. Their measured maximum frame time was 24.9964 seconds. The time-based adaptive plan assigned two workers, estimating 1,793.587 seconds (29.89 minutes) for the slowest chunk.

Eevee Next was attempted but was unavailable in this headless runner (headless_runner_engine_error). Cycles CPU is therefore the verified engine for AV-0001 on this runner class.

## Artifact-size evidence

The largest measured 1080p PNG sample was 3,125,759 bytes. A conservative maximum-frame-size extrapolation for 144 frames is 450,109,296 bytes (429.26 MiB), before small archive/encryption overhead. The current adaptive planner therefore considers both measured render time and estimated frame bytes, and enforces a 240 MiB maximum per-worker encrypted frame archive. The current-repository Actions artifact preflight retains a 30 MiB reserve and refuses work that would exceed the 500 MiB plan allowance based on that repository's artifacts. It cannot see account-wide artifacts in other repositories or private GitHub Packages usage; owner-side confirmation of shared storage headroom remains required before production dispatch.

## Clean-runner reproduction

A separate fresh standard runner re-authored the same pinned AV-0001 scene and re-rendered the benchmark sample frames.

- Preview sample frames: 1, 36, 72, 84, 96 and 144 — all six perceptual hashes matched with Hamming distance **0**.
- Final sample frames: 72, 84 and 96 — all three perceptual hashes matched with Hamming distance **0**.
- No missing, unexpected or perceptually mismatched sample frames.
- Exact PNG SHA-256 hashes were **not** byte-identical between the two runner hosts. The result is a perceptual reproduction pass, not byte-for-byte deterministic rendering.

## What this proves — and what it does not

**Proven:**
- Blender 5.2.5 Cycles CPU can author and render the actual AV-0001 scene on a free standard public runner.
- The measured sample costs support a bounded two-worker 1080p plan and a one-worker preview plan.
- The scene can be independently re-authored and its representative output reproduced perceptually on a clean runner.
- Sanitized benchmark/reproduction receipts can be produced without uploading creative files.

**Not yet proven:**
- Completion of all 144 preview frames through the real encrypted finalizer, selective on-disk corruption recovery, FFmpeg assembly, full decode and encrypted MP4 upload. A dedicated end-to-end preview-finalizer job is being rerun after fixing the Blender download fallback.
- Completion of the complete 144-frame 1080p final render.
- Artistic acceptance of the resulting film. Automated technical verification does not replace viewing and approving the actual video.
- Byte-identical PNG output across independent runner hosts.
