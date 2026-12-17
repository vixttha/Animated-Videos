# AV-0001 CPU Benchmark — 2026-12-17

**Result:** real-runner benchmark, fresh-runner sample reproduction and the full 144-frame preview finalizer smoke passed. The benchmark demonstrates a feasible denoised 1080p frame-size budget. It does not prove or authorize a complete final-film render. The full preview passed on the previous candidate using the earlier final.mp4.age name; a rerun against the corrected preview.mp4.age output name remains required.

## Provenance

- Repository: vixttha/Animolume-Studio
- Benchmark workflow run: https://github.com/vixttha/Animolume-Studio/actions/runs/49988445181
- Benchmark job: 154086010270 — passed
- Fresh-runner reproduction job: 154087388891 — passed
- Full preview finalizer job: 154087388859 — in progress at record update
- Sanitized benchmark report artifact: 17084804226
- Clean-runner reproduction report artifact: 17086208586
- Corrected preview finalizer report: pending job 154087388859
- Benchmark workflow candidate commit: 507fba61f0369ffc314e5d1309818eb8af6c155d
- Scene specification fingerprint: 1c295a8b6a152aa4f01d6ce5785ecb35b98579c2f9990279b39b1010253522e5
- Blender: 5.2.5 LTS
- Blender archive SHA-256: 6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204
- Runner: Ubuntu 24.04 standard public GitHub-hosted runner, x86_64, 4 vCPU, 15,701 MiB reported total memory
- Creative files uploaded by the benchmark: no; only a sanitized report artifact was uploaded

The benchmark and fresh-runner sample reproduction jobs passed. The fresh-runner report recorded perceptual-hash Hamming distance zero for all nine sampled frames; exact PNG hashes were not byte-identical. The full preview finalizer from the previous candidate passed; the corrected preview-output-name rerun is currently in progress.

## Measured CPU results

| Profile | Resolution | Engine | Samples | Denoising | Frames sampled | Mean per-frame | Estimated 144-frame time |
|---|---:|---|---:|---|---:|---:|---:|
| Preview | 640×360 | Cycles CPU | 16 | Off | 6 | 2.9386 s | 423.156 s (7.05 min) |
| Final benchmark | 1920×1080 | Cycles CPU | 16 | OpenImageDenoise on | 3 | 41.8498 s | 6,026.371 s (100.44 min) |

Final-resolution sample frames were 72, 84 and 96. Their measured frame times were approximately 41.46–42.13 seconds. The size-aware adaptive plan assigned three workers, 48 frames each, with a conservative estimated 2,014.406 seconds (33.57 minutes) for the slowest chunk.

Eevee Next was attempted but unavailable in this headless runner. Cycles CPU is therefore the verified engine for AV-0001 on this runner class.

## Artifact-size evidence

### 1080p final benchmark profile

The measured PNG sample sizes were:

- Frame 72: 1,129,728 bytes.
- Frame 84: 1,129,584 bytes.
- Frame 96: 1,135,145 bytes.

Using the maximum measured frame size for all 144 frames gives:

- Estimated frame set: 163,460,880 bytes (155.89 MiB).
- Project artifact budget: 482,344,960 bytes (460 MiB).
- Storage result: **PASS**, with substantial headroom.
- Adaptive plan: 3 workers × 48 frames.
- Conservative estimated chunk size: 54,486,960 bytes per worker.

The earlier non-denoised 1080p sample produced a conservative estimate above the project budget. Enabling OpenImageDenoise for the final benchmark profile reduced the estimated frame-set storage by approximately 70% while retaining 16 samples. The denoising setting is included in the scene manifest, worker receipt and settings fingerprint.

### 640×360 preview profile

The largest measured preview PNG was 441,869 bytes. A conservative maximum-frame-size extrapolation for 144 frames is 63,629,136 bytes (60.68 MiB), below the project budget. The size-aware preview plan uses one worker and estimates 423.156 seconds.

The benchmark report's preview adaptive-plan byte fields were initially generated without frame-size samples. The implementation has since been corrected to use the measured maximum preview-frame size and the same 240 MiB per-worker ceiling. The preview timing and frame-size samples above remain valid; a rerun is required to publish the corrected plan fields in a new report.

## Fresh-runner reproduction

A separate fresh standard runner re-authored the same pinned AV-0001 scene and re-rendered the representative samples.

- Preview sample frames: 1, 36, 72, 84, 96 and 144 — all six perceptual hashes matched with Hamming distance 0.
- Final sample frames: 72, 84 and 96 — all three perceptual hashes matched with Hamming distance 0.
- No missing, unexpected or perceptually mismatched sample frames.
- Exact PNG SHA-256 hashes were not byte-identical between runner hosts. This is a perceptual reproduction pass, not byte-for-byte deterministic rendering.

## What this proves — and what it does not

**Proven:**
- Blender 5.2.5 Cycles CPU can author and render the actual AV-0001 scene on a free standard public runner.
- The saved scene passes independent inspection.
- The denoised 1080p sample profile fits the conservative 460 MiB project frame-set budget.
- The measured samples support a three-worker 1080p plan under the configured timeout.
- The representative scene output can be reproduced perceptually on a clean runner.
- Sanitized benchmark/reproduction receipts can be produced without uploading creative files.

**Not yet proven:**
- Completing the current corrected-candidate full 144-frame preview finalizer against preview.mp4.age, including selective on-disk corruption recovery, FFmpeg assembly, full decode and encrypted upload.
- Completion of the full 144-frame 1080p final film.
- Artistic acceptance of the resulting film.
- Byte-identical PNG output across independent runner hosts.
- A permanent private archive for unreleased creative outputs.

GitHub Actions is restricted to first-party software development/testing and preview acceptance. The 1080p profile is used for bounded benchmark samples only; full final-film production is not enabled on GitHub-hosted Actions.
