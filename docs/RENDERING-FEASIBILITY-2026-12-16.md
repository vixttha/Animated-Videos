# AV-0001 Rendering Feasibility — V20 v0.0.0.2

## Result

**The rendering software and its bounded acceptance workload are feasible on free standard GitHub-hosted runners.** The full final film is not authorized for GitHub Actions and has not been rendered. The implementation uses GitHub Actions for software development/testing, not as a general render farm.

## Verified $0 route

- Standard public GitHub-hosted `ubuntu-24.04` runners only.
- CPU rendering; no GPU/larger runners.
- 4 vCPU, 16 GB RAM and 14 GB SSD runner class.
- Public-repository standard runner use has no per-minute charge, subject to GitHub's terms, concurrency, duration and excessive-use controls.
- Project caps: 8 concurrent matrix workers and 19,800-second job timeout.
- No paid compute, external provider, local machine, self-hosted runner, subscription, API credit or render farm.

## Actions terms boundary

GitHub's published terms describe Actions as a service for developing and testing applications. This implementation therefore limits the Actions workload to tests of Animolume Studio's own rendering software:

1. ordinary software CI and security regressions;
2. three representative 1920×1080 frames for final-profile performance and storage benchmarking;
3. the complete 144-frame 640×360 encrypted preview acceptance test.

The manual workflow offers only the preview profile and requires explicit owner authorization, the owner-controlled age identity and confirmation of shared storage headroom. The finalizer rejects a full final-profile run in the GitHub Actions environment. This is a conservative engineering interpretation, not a legal opinion or guarantee; GitHub's terms and service decisions control.

## Scene authoring feasibility

The actual AV-0001 scene is now built by a dependency-free Python authoring entry point executed inside Blender 5.2.5. It includes the original mechanical caretaker, articulated lamp arm, fixed feet/root, seedling, terracotta pot, greenhouse corner, procedural materials, static low camera and lighting. It is not a committed creative asset.

The builder writes a native `.blend` and a machine-readable manifest, then reopens the exact saved scene for independent inspection. The inspector validates the nine pinned source documents, script/scene/manifest fingerprints, asset/object inventory, rig hierarchy, fixed transforms, head discovery/return, lamp aim and frames 73–96 light ramp, camera framing, materials, external texture absence and silence.

## Actual CPU benchmark — run 49988445181

Benchmark job 154086010270 passed on a standard public runner. Fresh-runner sample reproduction job 154087388891 passed.

| Profile | Resolution | Samples | Denoising | Frames sampled | Mean frame time | Estimated full 144-frame time |
|---|---:|---:|---|---:|---:|---:|
| Preview | 640×360 | 16 | Off | 6 | 2.9386 s | 423.156 s (7.05 min) |
| Final benchmark | 1920×1080 | 16 | OpenImageDenoise on | 3 | 41.8498 s | 6,026.371 s (100.44 min) |

Eevee Next was attempted but unavailable in headless execution; Cycles CPU is the verified engine.

### 1080p storage feasibility

Measured PNG sizes for frames 72, 84 and 96 were 1,129,728, 1,129,584 and 1,135,145 bytes. Using the maximum sample size for every expected frame gives:

- Estimated 144-frame frame set: 163,460,880 bytes (155.89 MiB).
- Project artifact budget: 460 MiB.
- Storage estimate: **PASS**.
- Adaptive plan: 3 workers × 48 frames.
- Conservative estimated chunk size: 54,486,960 bytes per worker.
- Estimated slowest worker duration: 2,014.406 seconds (33.57 minutes).

The earlier non-denoised sample exceeded the project storage budget. Final-profile denoising reduced the conservative frame-set estimate by approximately 70%. Denoising is included in scene manifests, worker receipts and settings fingerprints.

### Preview feasibility

The six measured preview frames produced an estimated 423.156-second total for all 144 frames. The maximum sample PNG was 441,869 bytes; the conservative maximum-frame-size extrapolation is 63,629,136 bytes (about 60.68 MiB), within the project budget. The size-aware preview plan assigns one worker.

## Recovery and security

- Deterministic frame assignment; bounded worker count and retry count.
- Real PNG decoding, CRC/dimension checks and recomputed SHA-256.
- Exact job, scene, settings and renderer fingerprints.
- Missing/corrupt/stale frames only are rerendered.
- Empty chunk directories are valid recovery inputs, so total worker failure can fall back to bounded local recovery.
- Encrypted scene and frame artifacts; plaintext upload is rejected.
- Final preview is fully decoded and encrypted before upload.
- The full final-profile finalizer is blocked on GitHub Actions.

## Current evidence and remaining constraints

- Software regression suite: passed on the current development candidate.
- Synthetic distributed failure/recovery and clean-runner reproduction: passed.
- Actual AV-0001 scene authoring and independent inspection: passed in the benchmark job.
- Full 144-frame preview finalizer smoke: passed on the previous candidate in run 49985443206. The corrected preview.mp4.age output is being verified in run 49988445181, job 154087388859.
- Full 144-frame 1080p film: not rendered and not authorized on GitHub Actions.
- AV-LAW-001: unresolved.
- Public Actions artifacts are temporary; no permanent private creative archive is established.
- No artistic acceptance is claimed without actual preview playback review.

## Decision

Keep Option C. Use standard free public runners for software CI, bounded final-profile samples and the complete encrypted preview acceptance workload only. Preserve the 1080p profile and denoising benchmark for future planning, but do not dispatch a full final film render through GitHub Actions.
