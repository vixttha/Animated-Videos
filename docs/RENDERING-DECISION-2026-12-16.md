# AV-0001 Rendering Decision & Autonomous Production Feasibility — 2026-12-16

**Decision status:** NO-GO for creative compute under the current owner infrastructure restrictions. Research and route selection are complete. No provider, account, API key, spend, or render job is authorized by this record.
**Authority:** The owner delegated bounded technical and creative decisions to the single agent and requested zero-human-interaction production. This record makes those decisions without asking follow-up questions. That delegation does not silently repeal explicit prohibitions on paid infrastructure, alternative compute, local hardware, or creative rendering on GitHub Actions.
**Baseline:** `Production-Pipeline` at `62d87f7fc97289ce9a661c4de4d8daf8824e026e`; G1 accepted candidate remains `58a095633ae99b013c0e81da4207cf5c0a35278c`.

## 1. Executive decision

1. **Do not render AV-0001 yet.** No currently permitted compute route can create production assets, execute the Blender scene/animation pipeline, and render the final film while satisfying every current restriction.
2. **Do not repurpose GitHub Actions.** Its free public runners are not unrestricted compute. The current project-specific owner rule separately limits Actions to software development/testing and prohibits creative film rendering.
3. **Do not use a volunteer render farm.** The free option reviewed has a contribution/points economy, distributes scene work to volunteer machines, does not allow owner-provided render scripts, and publishes no confidentiality promise for uploaded scenes.
4. **Do not start a paid GPU service.** A managed GPU worker is the technically complete route, but it is an alternative paid provider and requires account terms, billing, credentials, and private-data controls that are not authorized.
5. **Preserve the existing project.** Keep G1 frozen. Reuse the current branch structure, accepted BART/Blender/FFmpeg evidence, Production-HQ, Asset-Library framework, and AV-0001 specification. Do not rebuild the foundation or create another repository/branch.
6. **Adopt zero-human operation as the target production mode.** Once a compute route is lawfully provisioned, the agent performs creative construction, rendering, validation, correction, packaging, and evidence preservation without routine owner prompts or review requests. A hard stop is used for policy, rights, budget, or irrecoverable technical failures.

## 2. Constraints that remain binding

- Cloud-only.
- Free standard GitHub-hosted public runners are the only currently permitted compute.
- No paid service, GPU rental, alternative cloud provider, third-party render farm, local workstation, or self-hosted runner is authorized.
- GitHub Actions remains limited to associated software-project development/testing; it is not a creative render farm.
- One agent, sequential `Head → Worker → Validate → Internal Auditor → Head`.
- No public release, no main merge, no external repository modification, and no new repository/branch under this decision.
- Original creative assets only unless exact rights and provenance are separately verified.
- AV-LAW-001 remains unresolved and is not inferred or changed here.

## 3. Current project capability — what can be reused

- G1 is accepted and frozen at 18/18 criteria. Its one-second rotating-cube fixture proves a bounded BART → Blender → FFmpeg software regression pipeline, not a production film or creative render service.
- The G1 test is pinned to Blender 5.2.5 and FFmpeg 9.1, includes the verified BART source snapshot, lossless PNG-to-PPM conversion, selective frame recovery, MP4 assembly/full decode, and clean-runner reproduction.
- The G1 scripts are fixture-specific: 24 frames, 640×360, and cube geometry. They are not a drop-in AV-0001 production renderer. Keep them frozen; create only a thin film-specific adapter when authorized compute exists.
- BART remains limited to its verified primitive creation, inspection, repair, and conversion functions. It is not the character generator, rigging system, or complete film pipeline.
- Blender remains the production tool for original modeling, materials, rigging, animation, scene, camera, lighting, and rendering.
- FFmpeg remains the video assembly and media-validation tool. Preserve the current LGPL-only/no-external-codec-library baseline unless a separate, evidence-backed codec decision is made.
- Production-HQ owns film identity and production records. Asset-Library remains an empty governance framework until a real asset is validated. AV-0001 remains a specification-only workspace.

## 4. Route research and decision matrix

| Route | Verified capability | Blocking issue | Decision |
|---|---|---|---|
| GitHub-hosted Actions | Free standard runners for public repositories; Blender supports background/headless rendering technically | GitHub's Additional Product Terms restrict hosted-runner activity to the associated software project's production, testing, deployment, or publication. Owner rules also prohibit creative film rendering there. | REJECT |
| SheepIt Render Farm | Free distributed Blender rendering using volunteer machines | Points are earned by sharing compute; projects can soft-pause when balances go too negative; scenes are distributed to contributors; custom owner scripts are disallowed; no confidentiality commitment was found in its terms. It is not a dependable zero-human private production route. | REJECT |
| blender.farm | Managed Blender rendering; RTX 5090; CLI and HTTP API for create/launch/status/download | Advertised free credits are not usable from a VM, cloud PC, or AI-agent sandbox; API access requires a credit purchase; published pricing is about $3/render-hour; it renders an existing `.blend` but does not provide the full asset-authoring worker. | REJECT UNDER CURRENT RULES |
| RunPod Secure Cloud GPU Pod | General-purpose GPU pod; Pod lifecycle can be controlled through CLI/REST API; one worker could run Blender Python, BART, Blender rendering, and FFmpeg | Paid alternative cloud compute. Published RTX 4090 Secure Cloud rate is $0.89/hour, excluding storage/other charges. Account/API credentials and security configuration are required. Not authorized. | CONDITIONAL TECHNICAL CANDIDATE ONLY |
| Blender Flamenco | Open-source render management and worker queue | Requires one or more worker computers, a manager, and shared storage on a network; conflicts with cloud-only/public-runner-only restrictions. | REJECT |
| Local workstation / spare PC / self-hosted runner | Technically capable of running Blender | Explicitly prohibited by the current cloud-only rule. | REJECT |

### Route findings

**GitHub Actions:** The current GitHub Additional Product Terms (effective 2026-08-27) say GitHub-hosted runners must be used for activity related to production, testing, deployment, or publication of the associated software project. The same section warns that misuse can lead to terminated jobs, runner restrictions, repository disabling, or account action. Free public-runner billing does not remove these restrictions.

**Blender CLI:** Blender supports background mode (`-b`), individual-frame rendering (`-f`), and animation rendering (`-a`) without a graphical display. This confirms the rendering software is capable; it does not grant permission to use a compute provider.

**SheepIt:** The service is free, but its FAQ explains that points are earned by sharing a computer to render other people's frames and spent when others render yours. Projects can be soft-paused when a point balance becomes too negative. Its FAQ also says project owners cannot use their own render script. Its terms do not provide a confidentiality commitment for uploaded scenes. These are decisive conflicts for this project.

**blender.farm:** Its current FAQ says the ten free credits (about 3h20m) cannot be used from a VM, cloud PC, container, or AI agent; the HTTP API and API-key creation unlock only after a credit purchase. Its published standard rate is about $3/render-hour. It is a useful managed renderer, but not a free autonomous cloud route and not a full asset-authoring environment.

**RunPod:** This is the most technically complete single-worker candidate if the infrastructure rule is ever changed. Its official documentation supports GPU Pod creation, start/stop/termination through CLI and REST API, and arbitrary container workloads. The RTX 4090 Secure Cloud listing is $0.89/hour at the time of this assessment. RunPod's terms make data security a shared responsibility and place application/data security on the customer; its docs warn that container storage is temporary and important work needs network-volume or external backups. It is therefore not treated as a confidentiality guarantee.

## 5. Conditional technical choice if infrastructure authority changes

**Preferred architecture:** one ephemeral managed GPU worker, not a multi-provider system and not a distributed community farm. The worker would host the pinned Blender/BART/FFmpeg toolchain and run both asset-authoring scripts and the final render. A single worker is proportionate for the first six-second film and avoids distributed-frame consistency and extra orchestration.

**Conditional provider candidate:** RunPod Secure Cloud, one RTX 4090 Pod. This is a research recommendation only. No account, API key, payment, pod, storage volume, or job has been created. The published $0.89/hour GPU rate is not a total-cost estimate; storage, transfer, idle time, and actual render duration must be included in a future hard budget.

**Why not select a render-only farm:** AV-0001 still needs original models, materials, rig, animation, camera, and lighting to be built. A render-only service accepts an existing `.blend`; it does not remove the need for an authorized Blender authoring environment. A single general-purpose worker avoids splitting creation and rendering across providers.

**Security prerequisite:** the GitHub repository is public. No unreleased `.blend`, model, rig, texture, render frame, or proprietary creative source may be committed to its public branches. Production source and outputs must remain in a private, access-controlled storage location. A provider's general statement that the customer retains ownership is not a substitute for confidentiality, retention, access-control, and deletion terms.

## 6. AV-0001 rendering and production profile

- Film: `AV-0001 — The Seedkeeper`.
- Duration: 6 seconds; frames 1–144 inclusive; 24 FPS; one continuous shot; silent.
- Preview: 640×360. Final target: 1920×1080, 16:9.
- Creative scope remains unchanged: compact 0.55 m mechanical greenhouse caretaker, struggling seedling, terracotta pot, small greenhouse corner, one warm maintenance lamp, cool ambient environment, no dialogue, no required audio, no external creative assets.
- First render-engine benchmark order: Eevee first for the restrained stylized scene; Cycles second only if Eevee cannot meet the visual acceptance criteria for glass, shadow, material, and lamp-light quality. This is a benchmark order, not a frozen final engine selection.
- Frame source of truth: individually validated image frames plus exact `.blend` source, settings, manifests, and checksums. Recover only missing or invalid frames.
- Initial delivery candidate: MP4 at 1920×1080, 24 FPS, six seconds, no audio, using the already verified native MPEG-4 Part 2 encoder in the LGPL-only FFmpeg configuration. Preserve the original frame sequence. Do not introduce H.264/libx264 or an external codec library without a separate licensing and architecture review.
- Do not lock samples, denoising, color management, shadows, transparency, or final render settings until the first authorized representative benchmark is measured.

## 7. Zero-human production workflow

After an authorized compute worker and private asset destination exist, the agent runs this single unattended lane:

1. **Preflight:** verify authority, film identity, exact dependency pins, private storage, rights register, worker limits, and zero-spend or pre-authorized cost ceiling. Fail closed if any check fails.
2. **Build original assets:** create the robot, plant, pot, greenhouse corner, and original materials from the existing specifications using Blender Python. Use BART only for the operations it actually supports.
3. **Validate assets:** dimensions, transforms, origins, normals, mesh integrity, material links, missing dependencies, camera visibility, and deterministic source hashes.
4. **Rig and animate:** create the rigid mechanical hierarchy; verify pivot positions, joint ranges, no collisions, planted feet, and the specified 144-frame performance.
5. **Assemble scene:** camera, environment, cool fill, warm lamp, color management, and lighting. Preserve the approved single-shot composition.
6. **Preview:** render 640×360, all 144 frames. Generate contact sheets and a complete preview. The agent performs the visual review against the creative acceptance criteria; no owner review prompt is used.
7. **Bounded correction:** make only changes within the approved creative specification. Permit at most two automatic correction passes per failed gate; then stop and preserve evidence rather than looping indefinitely.
8. **Benchmark:** test representative difficult frames, measure time/VRAM/RAM/storage, calculate the full-film estimate, and enforce the preconfigured cost and resource ceiling before final rendering.
9. **Final render:** render 1920×1080 at 24 FPS. Store a manifest and SHA-256 for every frame. Use one worker initially; do not add parallel workers until evidence shows they are necessary and authorized.
10. **Recovery and delivery:** resume only missing/invalid frames; assemble MP4; inspect metadata; perform full decode and complete playback review; verify frame count, duration, dimensions, frame rate, no audio, and checksums.
11. **Preservation:** retain the native `.blend`, original asset sources, scripts, exact settings, dependency pins, render manifests, frame hashes, final MP4, validation receipts, and internal-audit report in private storage. Update public HQ/catalog records with non-sensitive metadata only. Promote assets to Asset-Library only after all required gates pass.

**No-human rule:** no routine questions, approval prompts, manual uploads/downloads, manual render starts, or owner review gates during the production run. The agent is the producer, validator, and internal auditor in one sequential lane. Policy, rights, cost, security, or irrecoverable failures stop the run automatically; the agent does not bypass them or ask the owner to resolve them mid-run.

## 8. Activation gates

Creative execution may begin only when all of the following are true:

1. The owner infrastructure rule explicitly permits the chosen non-GitHub creative compute route.
2. Any paid ceiling is explicitly established and enforced in code/provider controls; no automatic top-up.
3. A private source/output destination exists and the provider's data handling is acceptable for unreleased intellectual property.
4. The worker supports the exact pinned Blender 5.2.5 build or a separately verified version change.
5. The worker can execute the required Blender Python authoring scripts, not merely render a pre-existing scene.
6. A representative benchmark proves visual quality, resource fit, recovery, and clean reproduction.
7. The production-specific adapter is kept separate from frozen G1 fixture scripts; G1 is not expanded or rerun for film work.

## 9. Final disposition

**Phase 5 remains BLOCKED after research. Phase 6 remains BLOCKED.** The production design is now decided, including the autonomous workflow and the conditional technical route, but the current infrastructure rules leave no authorized compute path. The next action is not to rebuild the pipeline or keep researching the same providers; it is to preserve this decision until the existing infrastructure authority changes. No questions are being sent to the owner, and no unauthorized compute will be used.

## 10. External source references

- GitHub Additional Product Terms — Actions: https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features
- GitHub Actions billing and usage: https://docs.github.com/en/actions/concepts/billing-and-usage
- Blender 5.3 command-line rendering: https://docs.blender.org/manual/en/latest/advanced/command_line/render.html
- SheepIt Terms of Use: https://api.sheepit-renderfarm.com/termsofuse
- SheepIt FAQ: https://api.sheepit-renderfarm.com/faq
- blender.farm FAQ: https://www.blender.farm/faq
- blender.farm HTTP API for scripts and AI agents: https://www.blender.farm/guide/api
- blender.farm pricing: https://www.blender.farm/pricing
- RunPod RTX 4090 pricing: https://www.runpod.io/gpu-models/rtx-4090
- RunPod Pod management/API: https://docs.runpod.io/pods/manage-pods
- RunPod data safety: https://docs.runpod.io/pods/maintenance-and-outages
- RunPod Terms of Service: https://www.runpod.io/legal/terms-of-service
- Blender Flamenco quickstart: https://flamenco.blender.org/usage/quickstart/
