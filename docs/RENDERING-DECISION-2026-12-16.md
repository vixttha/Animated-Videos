# AV-0001 Rendering Decision — V20 v0.0.0.2

**Decision:** Use Option C — adaptive rendering — for first-party software development and acceptance testing on free standard GitHub-hosted public runners. The GitHub Actions workflow is restricted to a complete 640×360 preview acceptance run. The 1920×1080 profile is permitted only for bounded benchmark samples. A complete final-film render is not enabled on GitHub-hosted Actions.

**Owner constraints:** $0 total cost; public standard runners only; CPU-only; no GPU/larger runners, paid compute, alternative providers, local rendering, self-hosted runners, third-party workloads or general-purpose render service. One sequential agent lane. No main merge or public release without separate approval.

**Implementation parent:** `Production-Pipeline` at `631e2fb598fdab289948871a27a2e00594ac9256`.  
**Accepted G1 candidate:** `58a095633ae99b013c0e81da4207cf5c0a35278c`.  
**V20 v0.0.0.1:** preserved and integrated into `Production-Pipeline`; no change to G1 or the accepted .1 contract.

## 1. Actions use boundary

GitHub's published terms describe Actions as a service for developing and testing applications. The implementation therefore limits Actions to tests of Animolume Studio's own first-party rendering software:

- software CI, schema and security regressions;
- a three-frame 1920×1080 benchmark to measure the final profile;
- a 144-frame 640×360 preview acceptance workload to exercise scheduling, encrypted worker artifacts, recovery, FFmpeg assembly, full decode and clean-runner reproduction.

The workflow does not provide full 1080p film production. The job contract marks `production_dispatch=false`, the manual workflow offers only `preview`, and the finalizer independently rejects a full final-profile run when `GITHUB_ACTIONS=true`. The final profile is available only for bounded benchmark samples.

This is a conservative engineering interpretation of the published terms, not a legal opinion or a guarantee of GitHub approval. The terms and GitHub's service decisions control.

## 2. Zero-cost runner policy

- Runner: standard public `ubuntu-24.04`.
- Verified runner class: 4 vCPU, 16 GB RAM, 14 GB SSD; no GPU.
- Cost: $0; no paid APIs, subscriptions, credits, storage or alternative compute.
- Matrix ceiling: 8 workers, below the documented GitHub Free concurrency ceiling of 20.
- Job timeout: 19,800 seconds (5.5 hours), below the six-hour hosted-job ceiling.
- Adaptive assignment is based on measured frame time and conservative frame-size estimates.
- Per-worker encrypted archive ceiling: 240 MiB.
- Total project artifact budget: 460 MiB, preserving reserve below the 500 MB GitHub Free allowance.
- Shared account storage remains an owner-confirmed prerequisite for any manual preview dispatch.

## 3. Option C — adaptive preview architecture

1. Verify the exact nine pinned AV-0001 source documents.
2. Author the original Blender scene from the machine-readable scene specification.
3. Independently reopen and inspect the saved `.blend` file.
4. Benchmark actual preview and final-profile sample frames on a standard public runner.
5. Build a deterministic plan using measured frame times and conservative frame-size samples.
6. Assign every preview frame exactly once, with at most eight workers.
7. Validate actual PNG structure, dimensions, CRCs, SHA-256 and job/scene/settings fingerprints.
8. Re-render only missing, corrupt, stale or invalid frames; bound recovery attempts.
9. Encrypt scene and worker artifacts before upload.
10. Assemble the preview through the pinned LGPL-only FFmpeg 9.1 build, fully decode it, encrypt it, and upload only ciphertext plus a sanitized report.

A full final-resolution film render is deliberately outside the current GitHub Actions execution scope.

## 4. AV-0001 scene contract

- Film: *The Seedkeeper*, six seconds, frames 1–144, 24 FPS, one 16:9 shot, silent.
- Preview: 640×360.
- Final benchmark profile: 1920×1080.
- Original mechanical caretaker, fixed-foot rig, articulated maintenance lamp, struggling seedling, terracotta pot and greenhouse corner.
- Nine canonical film source documents are pinned by exact blob SHA.
- Static low three-quarter 45 mm camera; no camera motion or depth of field.
- Root and feet remain fixed.
- Warm lamp illumination ramps from frame 73 through frame 96.
- Original procedural materials; no unpinned external textures or creative assets.

The Blender authoring worker now saves a native scene and a manifest, then reopens the exact saved scene for independent inspection. The inspector checks source pins, scene/manifest/script hashes, object inventory, rig parenting, fixed transforms, camera framing, lamp targeting and timing, surface-detail nodes, external image use and absence of audio.

## 5. Verified benchmark

Workflow run: [49985443206](https://github.com/vixttha/Animolume-Studio/actions/runs/49985443206).

- Benchmark job 154086010270: passed.
- Fresh-runner sample reproduction job 154087388891: passed.
- Full 144-frame preview finalizer job 154087388859: in progress on corrected candidate run 49988445181. The previous candidate passed run 49985443206.

| Profile | Samples | Denoising | Sample count | Mean frame time | Estimated 144-frame time |
|---|---:|---|---:|---:|---:|
| 640×360 preview | 16 | Off | 6 | 2.9386 s | 423.156 s (7.05 min) |
| 1920×1080 final benchmark | 16 | OpenImageDenoise on | 3 | 41.8498 s | 6,026.371 s (100.44 min) |

Eevee Next was attempted and was unavailable in the headless runner. Cycles CPU is the verified engine.

The denoised 1080p sample PNGs were 1,129,728, 1,129,584 and 1,135,145 bytes. The conservative 144-frame estimate is 163,460,880 bytes (155.89 MiB), below the 460 MiB project budget. The size-aware planner assigns three workers with 48 frames each, estimating approximately 54.49 MB and 2,014.406 seconds per worker.

The earlier non-denoised 1080p sample exceeded the project storage budget. Enabling denoising for the final benchmark profile reduced the estimated frame-set storage by about 70% while preserving 16 samples. The selected setting is fingerprinted and checked by the author, renderer and finalizer.

The full 144-frame 640×360 preview finalizer smoke passed on run 49985443206: all frames were validated, injected corruptions at frames 5, 72 and 144 were selectively recovered, the six-second MPEG-4 video fully decoded, and encrypted output round-trip passed with zero plaintext creative uploads. The corrected preview.mp4.age candidate is being exercised in run 49988445181.

These are sample-based estimates, not a completed final film or a runtime guarantee.

## 6. Security and retention

The repository is public; workflow artifacts are not treated as private.

- Never commit or upload plaintext unreleased creative files.
- Use age 1.4.0 for scene, frame chunks and preview video.
- Require owner-controlled `ANIMO_OUTPUT_AGE_IDENTITY` for the manual preview workflow.
- Use mode-0600 runner-temporary identity files; never print or upload them.
- Fail closed on missing identity, unexpected plaintext, invalid paths, bad hashes, corrupt archives or failed encryption.
- Upload only ciphertext and allow-listed sanitized JSON reports.
- Public Actions artifacts are temporary, not a permanent creative archive. The preview workflow uses short retention.

## 7. GitHub Actions policy basis

GitHub's Additional Product Terms for Actions include a "Use for Development and Testing" clause stating that Actions may only be accessed and used to develop and test applications. They also restrict hosted-runner activity unrelated to the production, testing, deployment or publication of the associated software project, and allow GitHub to restrict excessive public-runner usage. This project therefore treats the complete 640×360 preview as an acceptance test of Animolume Studio's own rendering software. It does not treat a complete 1080p creative film as software CI. The full final-film render remains disabled on GitHub-hosted Actions.

Official source: https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#actions

## 8. Preserved boundaries and current status

- G1 remains accepted and frozen.
- V20 v0.0.0.1 remains integrated in `Production-Pipeline`.
- Production-HQ remains the film-record authority.
- Asset-Library remains the asset-governance authority.
- AV-LAW-001 remains unresolved.
- No final 1080p film has been rendered.
- No creative output has been released.
- No main merge or public release is included in this milestone.

## Official references

- [GitHub Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service)
- [GitHub Actions billing and usage](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
- [GitHub Actions limits](https://docs.github.com/en/actions/reference/limits)
- [GitHub workflow artifacts](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts)
- [Blender 5.2 command-line rendering](https://docs.blender.org/manual/en/5.2/advanced/command_line/render.html)
- [age v1.4.0 release](https://github.com/FiloSottile/age/releases/tag/v1.4.0)
