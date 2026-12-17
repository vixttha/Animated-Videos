# AV-0001 Rendering Decision & Autonomous Production Feasibility — revised for V20 v0.0.0.2

**Decision status:** GO only for bounded development and testing of the first-party Animolume Studio application and its associated rendering software project on free standard GitHub-hosted public runners. AV-0001 may be used as a first-party integration/acceptance-test workload to exercise that software. This is not permission to use Actions as an independent film-production service, for general-purpose rendering, third-party workloads or render-as-a-service.

**Authority:** The owner selected Option C — Adaptive Rendering and explicitly authorized V20 v0.0.0.2 implementation. The project remains $0, cloud-only and single-agent. No paid service, larger/GPU runner, alternative cloud provider, local machine or self-hosted runner is permitted.

**Exact implementation parent:** `Production-Pipeline` at `631e2fb598fdab289948871a27a2e00594ac9256`.  
**Accepted G1 candidate:** `58a095633ae99b013c0e81da4207cf5c0a35278c`.  
**v0.0.0.1 contract:** preserved unchanged.

## 1. Corrected GitHub Actions interpretation

The prior record was too restrictive when it treated GitHub-hosted runners as categorically prohibited for rendering.

The current GitHub Additional Product Terms for Actions (effective 2026-08-27) do **not** state a blanket prohibition on rendering. They prohibit GitHub-hosted runner activity unrelated to the production, testing, deployment or publication of the software project associated with the repository. The same terms state that Actions may only be accessed and used to develop and test applications, prohibit disproportionate server burden and commercial Actions-as-a-service offerings, and allow GitHub to restrict excessive public-repository usage.

Animolume Studio's repository is the first-party software project that implements the studio's rendering application and pipeline. AV-0001 is used here as the project's bounded first-party integration/acceptance-test workload: it exercises scene authoring, frame scheduling, recovery, secure output and video verification. The permission being relied on is the development/testing of that associated application, not a blanket right to use Actions to manufacture unrelated creative deliverables. This narrow use remains subject to GitHub's interpretation and all service limits. It does **not** authorize arbitrary unrelated film rendering, third-party/customer jobs, a public render service, a serverless compute platform or excessive usage. If a workflow cannot be shown to develop or test the associated application, it must not run on GitHub Actions.

This is an engineering interpretation of the published terms, not a legal opinion or guarantee of GitHub approval. The applicable terms and service limits take precedence.

## 2. $0 compute decision

Use only standard public GitHub-hosted `ubuntu-24.04` runners.

Verified standard public runner specification:
- 4 vCPU
- 16 GB RAM
- 14 GB SSD
- No GPU
- Standard runner use is free for public repositories, subject to GitHub's service terms, concurrency limits, job-duration limits and abuse controls; this is not an unlimited-compute entitlement.

Relevant service limits:
- Standard GitHub Free runner concurrency: 20 jobs.
- Maximum GitHub-hosted job duration: 6 hours.
- Public artifact retention: maximum 90 days.
- GitHub Free artifact storage allowance: 500 MB.
- GitHub may restrict excessive public-runner use.

Project controls are deliberately lower:
- Maximum adaptive matrix parallelism: 8 workers.
- Job timeout: 19,800 seconds (5.5 hours), leaving margin below GitHub's six-hour ceiling.
- No GPU/larger runners.
- No automatic unbounded retries.
- No persistent artifact accumulation; only short-lived, encrypted production artifacts and sanitized test receipts.
- No paid storage, API, subscription, compute or external provider.

## 3. Option C — Adaptive rendering

The renderer measures actual frame costs, then chooses the smallest worker count that meets the target chunk duration. Small workloads use one runner. Larger workloads are balanced over a bounded matrix of standard public runners. It never assumes that more runners are always faster.

1. Build the AV-0001 scene from the canonical nine pinned source documents.
2. Benchmark representative preview and final-resolution frames on a real public runner.
3. Estimate per-frame costs from measured timings.
4. Assign every expected frame exactly once using deterministic longest-processing-time balancing.
5. Render only missing or invalid frames.
6. Validate actual PNG files, recompute hashes and bind them to exact job, scene, settings and renderer fingerprints.
7. Encrypt creative source and frame chunks before they leave a runner.
8. Decrypt and validate on the finalizer runner, assemble through the existing LGPL-only FFmpeg 9.1 build, fully decode, and encrypt the final MP4 before upload.

## 4. AV-0001 remains the first-party workload

- Six seconds, frames 1–144, 24 FPS, one continuous shot, silent.
- Preview: 640×360.
- Final target: 1920×1080.
- Original assets only: 0.55 m caretaker, rigid mechanical lamp arm, struggling seedling, terracotta pot and compact greenhouse corner.
- No external creative assets, textures, fonts, music or audio.
- Lamp illumination ramps over frames 73–96; root and feet remain fixed.
- Visual acceptance remains separate from automated technical acceptance. Automated checks cannot claim subjective artistic acceptance.

## 5. Rendering engine and benchmark

Benchmark Eevee Next and Cycles CPU where the headless runner supports them. The AV-0001 benchmark confirmed Cycles CPU at 16 samples on the standard public runner; Eevee Next was unavailable in headless execution. The current verified profile uses Cycles CPU, 16 samples, denoising disabled and Standard color management. These are technical settings, not an artistic quality acceptance.

Benchmark evidence contains runner facts, exact Blender version/archive SHA, engine availability, sample settings, frame timings, total runner memory, sample frame sizes and hashes, and sample-based full-film estimates. It does not claim process peak memory and does not upload the scene, frame images or contact sheets. Actual results and the clean-runner comparison are preserved in AV-0001-CPU-BENCHMARK-2026-12-17.md.

## 6. Secure output handling

The repository is public. GitHub documents that signed-in users with read access to a repository can download workflow artifacts; public repository artifacts are therefore treated as publicly accessible.

- Never commit unreleased creative source or outputs.
- Never upload plaintext `.blend`, mesh, texture, PNG, EXR, MP4 or other creative files to public Actions artifacts.
- Use age 1.4.0 encryption for scene, frame chunks and final video.
- The production workflow requires the owner-controlled Actions secret `ANIMO_OUTPUT_AGE_IDENTITY`.
- The secret is written only to a mode-0600 runner-temporary file, never printed, committed or uploaded.
- Every upload directory is scanned; only `.age` ciphertext and allow-listed sanitized JSON reports may be uploaded.
- Missing/malformed identity, failed encryption, unexpected plaintext or failed integrity checks stop the workflow.
- CI uses ephemeral test-only identities; these never protect production assets.
- Encrypted artifacts are still temporary GitHub artifacts (maximum 90 days). They are not a permanent archive or a confidentiality guarantee beyond the encryption key.

## 7. Recovery and delivery

Native PNG frames are authoritative. Recovery reads the actual files, validates PNG structure/CRC/dimensions, recomputes SHA-256, and checks the job/scene/settings fingerprints. A manifest's `valid` boolean is never trusted on its own. Retain only verified unchanged frames; regenerate missing, corrupt, stale or tampered frames.

FFmpeg receives temporary lossless PPM P6 intermediates generated from validated RGB8 PNGs, because the frozen FFmpeg 9.1 build intentionally enables its PPM decoder and native MPEG-4 encoder. PPM intermediates are deleted after assembly. The MP4 must have exactly one video stream, 24 FPS, 144 frames, six seconds, expected dimensions, no audio, correct codec and successful full decode. The final MP4 is encrypted before upload.

## 8. Preserved boundaries

- G1 remains accepted/frozen; no G1 script, workflow, threshold or evidence is changed.
- v0.0.0.1 schemas, manifest, API and tests remain unchanged.
- BART remains limited to its verified primitive creation/inspection/repair/conversion functions; Blender builds the custom robot, rig, plant and environment.
- Production-HQ owns film records; Asset-Library remains empty until an asset passes its independent technical and artistic acceptance.
- AV-LAW-001 remains unresolved; creative rights remain reserved.
- One agent, one branch, sequential Head → Worker → Validate → Internal Auditor → Head.
- No main merge, public release, new repository, external repository writes or paid infrastructure.

## 9. Current disposition

V20 v0.0.0.2 is the authorized implementation milestone. Software regression, distributed synthetic failure recovery, the real AV-0001 CPU benchmark and fresh-runner perceptual reproduction have passed. The full 144-frame AV-0001 preview finalizer smoke is still pending successful execution; the complete 144-frame 1080p final render is not yet verified. The production workflow remains manual-dispatch-only and fail-closed until the owner encryption identity is configured and the owner confirms account-wide shared Actions/Packages storage headroom through the required dispatch input. No completed AV-0001 film is claimed until actual files and full validation evidence exist.

## 10. Official references

- GitHub Additional Product Terms — Actions: https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features
- GitHub-hosted runner specifications: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- GitHub Actions limits: https://docs.github.com/en/actions/reference/limits
- GitHub workflow artifacts and access: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts
- GitHub artifact download permissions: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts
- Blender 5.2 command-line rendering: https://docs.blender.org/manual/en/5.2/advanced/command_line/render.html
- age v1.4.0 release and checksums: https://github.com/FiloSottile/age/releases/tag/v1.4.0
