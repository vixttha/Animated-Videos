# Animolume Studio

A zero-cost, first-party animation software and production workspace. The project is being built to author original Blender scenes, schedule and validate frames, recover interrupted work, assemble video, and preserve provenance without paid infrastructure.

**Current state (2026-12-17):** the production foundation is established; V20 v0.0.0.2 has passed its software regression suite and 1080p sample/storage benchmark. The complete 144-frame preview acceptance smoke passed on the previous candidate; the corrected preview-output name is being rerun on the current candidate. No completed film is claimed.

## Project rules

- $0 only: no paid compute, subscriptions, API credits, paid render farms or automatic top-ups.
- Cloud-only public standard GitHub-hosted runners; CPU rendering, no GPU/larger runners.
- No local or self-hosted rendering and no alternative compute provider.
- One sequential agent lane; no agent swarm.
- Original creative assets only unless third-party rights are verified and separately approved.
- No plaintext creative files in public Git history or public Actions artifacts.
- No merge to main or public release without explicit owner approval.
- AV-LAW-001 remains unresolved; creative-material rights remain reserved.

## Repository responsibilities

| Branch | Responsibility |
|---|---|
| main | Curated public studio identity and approved publication information |
| Production-Pipeline | Permanent production-engineering software and reusable pipeline contracts |
| Production-HQ | Film identities, specifications, plans and histories |
| Asset-Library | Reusable asset identities, versions, provenance, validation and promotion |
| film/AV-0001-the-seedkeeper | Canonical source documents for the first film |
| development/v0.0.0.2 | Isolated adaptive-rendering implementation candidate |

G1 remains accepted and frozen. V20 v0.0.0.1 is integrated into Production-Pipeline at 631e2fb598fdab289948871a27a2e00594ac9256. V20 v0.0.0.2 is a separate candidate based on that exact parent; it is not merged.

## Rendering status

The first film specification is AV-0001, The Seedkeeper: six seconds, 144 frames, 24 FPS, one silent 16:9 shot.

- Scene authoring: original Blender Python builder plus independent saved-scene inspector.
- Verified engine: Blender 5.2.5 Cycles CPU; Eevee Next is unavailable in the headless runner.
- Preview profile: 640×360, 16 samples, denoising off.
- Final benchmark profile: 1920×1080, 16 samples, OpenImageDenoise on.
- 1080p sample benchmark: three representative frames; conservative 144-frame storage estimate 155.89 MiB, within the 460 MiB project budget; adaptive estimate three workers.
- Preview acceptance: a full encrypted 144-frame preview, corruption recovery, FFmpeg assembly, full decode and fresh-runner reproduction are being verified.

GitHub Actions is used only for first-party software development and acceptance testing. The manual workflow is preview-only. The 1080p profile is used for bounded benchmark samples; full final-film production is not enabled on GitHub-hosted Actions. See the owner authorization addendum.

## Roadmap

| Phase | Status |
|---|---|
| 1. Consolidate foundation | Complete |
| 2. Establish Production-HQ | Complete |
| 3. Establish Asset-Library | Framework complete; catalog empty |
| 4. Prepare The Seedkeeper | Specification complete; authoring worker implemented |
| 5. Resolve rendering | Software implementation and 1080p sample feasibility passed; full preview acceptance pending |
| 6. First actual film | Blocked pending a separately verified zero-cost, policy-compliant final-film route and rights resolution |
| 7. Reusable production system | Foundation ready; asset promotion awaits accepted assets |

## Key records

- [Master Production Blueprint](docs/MASTER-PRODUCTION-BLUEPRINT.md)
- [Seven-Phase Roadmap](docs/ROADMAP-EXECUTION-2026-12-16.md)
- [Branch Responsibility Map](docs/BRANCH-RESPONSIBILITY-MAP.md)
- [Rendering Decision](docs/RENDERING-DECISION-2026-12-16.md)
- [Rendering Feasibility](docs/RENDERING-FEASIBILITY-2026-12-16.md)
- [Owner Authorization Addendum](docs/OWNER-AUTHORIZATION-ADDENDUM-2026-12-17.md)
- [V20 v0.0.0.2 Acceptance Criteria](docs/V0.0.0.2-ACCEPTANCE.md)
- [V20 v0.0.0.2 Implementation](docs/V0.0.0.2-IMPLEMENTATION.md)
- [AV-0001 CPU Benchmark Evidence](docs/AV-0001-CPU-BENCHMARK-2026-12-17.md)

The technical acceptance of a preview is not artistic acceptance or completion of the film.
