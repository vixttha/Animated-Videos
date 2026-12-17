# V20 v0.0.0.2 — GitHub-Native Adaptive Rendering Implementation Plan

> **For agentic workers:** This plan is executed by the same authorized agent in one sequential lane. No subagents or parallel agents are used. Steps use checkbox syntax for tracking.

**Goal:** Extend the frozen V20 foundation into a $0, GitHub-native, adaptive Blender CPU rendering pipeline that can author AV-0001, distribute frames safely across standard public runners, recover only invalid work, and deliver verifiable encrypted output.

**Architecture:** Keep G1 and v0.0.0.1 unchanged. Add a versioned rendering subsystem with separate AV-0001 scene authoring, benchmark, adaptive planning, file-based inventory/recovery, encrypted artifact transport, and FFmpeg assembly. Use a single runner for small workloads and a bounded matrix of standard runners when measured work justifies distribution.

**Tech Stack:** Blender 5.2.5 Python API; Python 3.12 standard library; existing pinned LGPL-only FFmpeg 9.1 build; pinned age 1.4.0 CLI for authenticated encrypted output; GitHub Actions standard `ubuntu-24.04` public runners.

**Spec:** Issue #6 and the owner-approved eight-item scope; canonical AV-0001 specifications at `film/AV-0001-the-seedkeeper`; accepted G1 and v0.0.0.1 contracts on the exact parent baseline.

## Global Constraints

- Exact parent: `Production-Pipeline` at `631e2fb598fdab289948871a27a2e00594ac9256`.
- $0 total cost: no paid compute, APIs, storage, subscriptions, GPU/larger runners, external render farms, alternative cloud, local or self-hosted compute.
- Standard public GitHub-hosted runners only; `ubuntu-24.04`; 4 vCPU, 16 GB RAM, 14 GB SSD.
- GitHub Free standard-runner concurrency hard ceiling is 20; project default matrix ceiling is 8 and each job remains below GitHub's six-hour job limit.
- Actions must remain directly associated with development, testing, production, deployment or publication of this repository's Animolume Studio software project; no general-purpose render service, third-party customer workload, disproportionate use, or activity outside the applicable GitHub terms.
- Public repository artifacts are downloadable by repository readers. Never upload unreleased .blend files, source assets, frames, contact sheets or video in plaintext.
- Encrypted artifacts require a configured owner-controlled decryption identity. Fail closed when the production identity is absent; CI may use ephemeral test-only identities.
- Preserve G1 frozen scripts, workflows, evidence and acceptance unchanged.
- Preserve v0.0.0.1 schemas, manifest, APIs and tests; add a new versioned rendering contract.
- Preserve original-only creative assets, AV-LAW-001 unresolved, and creative rights reserved.
- One agent, one branch, sequential Head → Worker → Validate → Internal Auditor → Head.
- No new repository, external repository writes, main merge, release, public creative asset promotion or publication.
- Stop at merge review against Production-Pipeline.

## Review Focus

- Stale or tampered frame files must never be trusted from manifest assertions alone; tests must decode the real PNG, recompute SHA-256 and bind it to exact job/scene/settings fingerprints.
- Matrix retries and resumed workflows must be idempotent; tests must prove duplicate workers cannot silently overwrite a valid frame.
- Public Actions artifacts must contain ciphertext only for creative content; tests must reject plaintext creative file paths and missing decryption identities.
- Untrusted frame names, symlinks, archive paths and malformed metadata must not escape the designated output directory.
- Adaptive chunking must remain deterministic, respect 20 concurrent jobs, cap default parallelism at 8, and avoid six-hour job timeouts.
- FFmpeg must retain the pinned LGPL-only/no-external-library policy; metadata and full decode must reject wrong duration, dimensions, FPS, frame count or unexpected audio.
- AV-0001 authoring must use the canonical specification, create the full 144-frame scene, keep feet/root fixed, align the warm light ramp to frames 73–96, and emit a deterministic scene manifest.

---

### Task 1: Correct the rendering authority record and add v0.0.0.2 contract

**Files:**
- Modify: `docs/RENDERING-DECISION-2026-12-16.md`
- Modify: `docs/RENDERING-FEASIBILITY-2026-12-16.md`
- Create: `docs/V0.0.0.2-IMPLEMENTATION.md`
- Create: `docs/V0.0.0.2-ACCEPTANCE.md`
- Create: `schemas/rendering/render-job.schema.json`
- Create: `production/jobs/AV-0001-render-v002.json`
- Test: `tests/rendering/test_contract.py`

**Interfaces:**
- Preserve the v0.0.0.1 `job_contract.py` interface unchanged.
- New manifest pins the exact nine canonical film files by blob SHA and current pipeline parent.
- New contract records profile, scene, renderer, runner policy, rights, encryption requirement and execution mode.

- [ ] Write tests that accept the bounded first-party Actions use and reject general-purpose rendering, paid providers, GPU runners, plaintext creative artifacts and third-party workloads.
- [ ] Run tests and observe the expected failures.
- [ ] Implement a closed v0.0.0.2 schema/validator without changing v0.0.0.1.
- [ ] Correct the policy language using the current GitHub Additional Product Terms: no blanket rendering ban, but strict association with this software project and its development/testing/production, non-excessive use and service limits.
- [ ] Run contract tests and validate both old and new manifests.

### Task 2: Build the AV-0001 Blender authoring worker and real CPU benchmark

**Files:**
- Create: `scripts/rendering/author_av0001.py`
- Create: `scripts/rendering/render_chunk.py`
- Create: `scripts/rendering/benchmark.py`
- Create: `tests/rendering/test_authoring_contract.py`
- Create: `.github/workflows/v002-render-benchmark.yml`

**Interfaces:**
- Blender invocation: `blender -b --factory-startup --python scripts/rendering/author_av0001.py -- --output <scene.blend> --manifest <scene.json> --profile preview|final`.
- Render invocation: `blender -b <scene.blend> --python scripts/rendering/render_chunk.py -- --frames 1,2,... --output-dir <dir> --profile preview|final`.
- Benchmark report is sanitized JSON only; no creative scene or rendered frame is uploaded.

- [ ] Test authoring manifest identities, frame range, object/rig names, fixed root/feet and lamp ramp.
- [ ] Run the tests and observe failures.
- [ ] Implement original robot, rigid articulated lamp arm, drooping seedling, terracotta pot, compact greenhouse corner, camera and motivated lighting using canonical specs only.
- [ ] Render representative preview and final-resolution frames on an actual free `ubuntu-24.04` public runner; compare Eevee and Cycles CPU where available.
- [ ] Record runner, Blender build, engine, samples, frame timings, memory, image dimensions and resource estimate.
- [ ] Keep all generated creative files ephemeral during the benchmark; upload only sanitized metrics and hashes.

### Task 3: Implement deterministic adaptive frame distribution

**Files:**
- Create: `scripts/rendering/adaptive_planner.py`
- Create: `tests/rendering/test_adaptive_planner.py`

**Interfaces:**
- `build_plan(frame_numbers, timing_samples, max_runners=8, github_concurrency_limit=20, target_job_seconds=2400, job_timeout_seconds=19800) -> dict`.
- Output includes stable worker IDs, exact frame lists, estimated durations, concurrency ceiling and source fingerprints.
- Use measured per-frame timings and deterministic longest-processing-time balancing; use deterministic even chunks when no timings exist.

- [ ] Test zero/one/many worker plans, skewed timing, deterministic tie-breaking, 20-job ceiling, 8-runner default ceiling, empty inputs and timeout rejection.
- [ ] Observe red tests.
- [ ] Implement the planner and JSON matrix output.
- [ ] Verify every frame appears exactly once and no chunk exceeds the configured budget.

### Task 4: Implement real file-based inventory, validation and recovery

**Files:**
- Create: `scripts/rendering/frame_inventory.py`
- Create: `schemas/rendering/frame-inventory.schema.json`
- Create: `tests/rendering/test_frame_inventory.py`

**Interfaces:**
- `inspect_frame(path, frame_number, expected_size) -> receipt`.
- `scan_inventory(output_dir, job_fingerprint, scene_fingerprint, settings_fingerprint, profile) -> inventory`.
- `plan_recovery(inventory, expected_frames, current_fingerprints) -> recovery_plan`.

- [ ] Test valid PNG, corrupt CRC, truncated PNG, wrong dimensions, missing frame, changed bytes, stale scene/settings fingerprints, duplicate frames, symlink/path traversal, interrupted atomic write and stale manifest.
- [ ] Observe red tests.
- [ ] Implement actual PNG decoding, SHA-256 recomputation, safe path checks and atomic inventory writes.
- [ ] Prove only missing/invalid frames are scheduled and verified frames are never overwritten.

### Task 5: Implement encrypted output and safe artifact transfer

**Files:**
- Create: `scripts/rendering/secure_output.py`
- Create: `tests/rendering/test_secure_output.py`
- Create: `docs/OUTPUT-SECURITY.md`

**Interfaces:**
- `validate_identity(identity_file) -> recipient`.
- `encrypt_file(source, destination, recipient) -> receipt`.
- `decrypt_file(source, destination, identity_file) -> receipt`.
- `assert_ciphertext_only(upload_root) -> list[receipt]`.

- [ ] Test absent/malformed identity, round-trip encryption, wrong identity, ciphertext tampering, plaintext leakage, symlink and path escape, and cleanup of plaintext temporary files.
- [ ] Observe red tests.
- [ ] Pin and checksum age 1.4.0 Linux x64; use an ephemeral test identity in CI.
- [ ] Implement owner-identity-gated encryption for .blend, frames and final video. The production workflow must fail closed if `ANIMO_OUTPUT_AGE_IDENTITY` is absent.
- [ ] Never upload plaintext creative assets or outputs. Only sanitized benchmark receipts and ciphertext artifacts may leave a runner.

### Task 6: Integrate FFmpeg and final video verification

**Files:**
- Create: `scripts/rendering/assemble_video.py`
- Create: `tests/rendering/test_assemble_video.py`

**Interfaces:**
- `assemble_video(frame_dir, manifest, ffmpeg_bin, ffprobe_bin, output_path) -> receipt`.
- `validate_video(video_path, expected_profile, ffprobe_bin, ffmpeg_bin) -> receipt`.

- [ ] Test missing frames, sequence gaps, duplicate frames, wrong PNG dimensions, wrong FPS, duration, frame count, codec, unexpected audio and truncated/corrupt MP4.
- [ ] Observe red tests.
- [ ] Use the existing signed FFmpeg 9.1 build and native MPEG-4 Part 2 encoder; do not modify G1 build scripts.
- [ ] Validate six seconds, 144 frames, 24 FPS, 16:9 dimensions, silent stream inventory, metadata and full decode.
- [ ] Encrypt the final video before upload.

### Task 7: Add adaptive production workflow and failure-injection coverage

**Files:**
- Create: `.github/workflows/v002-adaptive-render.yml`
- Create: `.github/workflows/v002-render-integration.yml`
- Create: `tests/rendering/test_failure_recovery.py`
- Create: `tests/rendering/fixtures/` (synthetic, non-creative test fixtures only)

**Interfaces:**
- Software CI uses no production secrets and only synthetic fixtures.
- Manual production dispatch uses the owner-controlled `ANIMO_OUTPUT_AGE_IDENTITY` secret, standard `ubuntu-24.04` runners, dynamic matrix and ciphertext-only artifacts.
- Production dispatch is not triggered by arbitrary pull requests.

- [ ] Test worker failure, missing artifact, duplicate artifact, interrupted job, rerun, corrupt encrypted artifact, stale fingerprints and clean-runner reproduction.
- [ ] Observe red tests.
- [ ] Implement plan → author/encrypt → adaptive render matrix → encrypted chunk artifacts → decrypt/validate/recover → FFmpeg assemble/decode → encrypt final output.
- [ ] Set `fail-fast: false`, bounded retries, `max-parallel <= 8`, job timeout below six hours and no automatic unbounded reruns.
- [ ] Upload only synthetic fixture outputs in plaintext; production creative artifacts remain encrypted.
- [ ] Run actual integration workflow on free public runners.

### Task 8: Same-agent internal audit, correction and merge review

**Files:**
- Modify: `docs/V0.0.0.2-ACCEPTANCE.md`
- Create: `docs/V0.0.0.2-INTERNAL-AUDIT.md`
- Modify: `docs/ROADMAP-EXECUTION-2026-12-16.md`

- [ ] Re-read the exact parent and complete diff.
- [ ] Verify G1 files and accepted evidence are byte-for-byte unchanged.
- [ ] Verify v0.0.0.1 schemas, manifest, public API and tests remain unchanged.
- [ ] Verify all nine AV-0001 specification pins.
- [ ] Verify no paid services, secret values, plaintext creative outputs, third-party creative assets or external repository writes.
- [ ] Run all rendering tests, existing v0.0.0.1 tests, syntax/compile checks and all public-runner workflows.
- [ ] Perform same-agent adversarial review, repair all critical/important findings, and rerun affected plus full suites.
- [ ] Capture exact final commit and workflow evidence.
- [ ] Stop at merge review against `Production-Pipeline`; do not merge, release or change main.

