# Animated Videos — Production Pipeline

**Permanent V20 production-engineering workspace.** This branch owns shared production-engineering capabilities, templates, manifests, toolchain evidence and G1 acceptance. It is not the film catalog, asset catalog or public studio homepage.

## Current state — 2026-12-16

- V20 decision register: 202 unique records; 201 approved and `AV-LAW-001` intentionally unresolved.
- G1: **ACCEPTED AND FROZEN** — [workflow #49920702717](https://github.com/vixttha/Animated-Videos/actions/runs/49920702717), accepted candidate `58a095633ae99b013c0e81da4207cf5c0a35278c`, 18/18 criteria passed, primary and independent fresh-runner jobs passed.
- Phase 1 foundation consolidation: complete.
- Phase 2 Production-HQ: established.
- Phase 3 Asset-Library: established; catalog intentionally empty.
- Phase 4 The Seedkeeper: complete preproduction specification on its own film branch; no production assets or animatic built.
- Phase 5 rendering: feasibility research complete; no compliant creative-render route exists under current restrictions.
- Phase 6 first film: blocked by Phase 5.
- Phase 7 reusable system: governance foundation established; no asset promotion yet.
- `main` remains unchanged at `9335fdf77d64a466bb684d3ecc84234562f41ade`.

## Branch responsibilities

- `main`: curated public studio homepage.
- `Production-Pipeline`: technical production engine, shared capabilities, G1 software tests and evidence.
- `Production-HQ`: film identities, creative specifications, production plans and histories.
- `Asset-Library`: reusable asset identities, versions, provenance, validation and promotion records.
- `film/AV-0001-the-seedkeeper`: AV-0001 film-specific source and production records.
- `BART`: asset-engineering toolkit source snapshot.
- `Provenistem`: project ideas and feature catalog.
- `A.R.C.H`: repository branch library and workspace coordination; not a scheduler.
- `README-HQ`: documentation design and history.

See [branch responsibility map](docs/BRANCH-RESPONSIBILITY-MAP.md) and [roadmap execution record](docs/ROADMAP-EXECUTION-2026-12-16.md).

## Engineering records

- `docs/MASTER-PRODUCTION-BLUEPRINT.md`: consolidated V20 architecture.
- `docs/DECISION-REGISTER.json`: 202 decision identities and traceability mappings.
- `docs/G0-PREREQUISITE-CLOSURE.md`: G1 prerequisites and roadmap update.
- `docs/G1-EXECUTION-SCOPE.md`: bounded G1 software test.
- `docs/G1-ACCEPTANCE-2026-12-16.md`: final 18-criterion acceptance and internal audit.
- `docs/G1-FREEZE-2026-12-16.md`: frozen G1 baseline and change-control rule.
- `docs/RENDERING-FEASIBILITY-2026-12-16.md`: verified rendering-policy finding and blocker.
- `docs/ROADMAP-EXECUTION-2026-12-16.md`: status and exit conditions for all seven phases.
- `docs/BRANCH-RESPONSIBILITY-MAP.md`: exact branch roles and pinned revisions.
- `LICENSE.md`: PolyForm Strict 1.0.0 applies only to original pipeline software in `scripts/g1/` and `.github/workflows/g1-pipeline-smoke.yml`; creative materials remain separately reserved.
- The original Seedkeeper planning drafts remain here for traceability. The canonical completed AV-0001 specification is on [the film branch](https://github.com/vixttha/Animated-Videos/tree/film/AV-0001-the-seedkeeper).

## Tool responsibilities

BART is used only within verified capabilities: primitive creation, read-only inspection, conversion and bounded mesh repair. Blender handles custom modeling, materials, rigging, animation, scenes, camera, lighting and rendering. FFmpeg handles ordered frame assembly and media inspection. The G1 PPM intermediary and LGPL verification are part of the tested software pipeline; they are not a final-film delivery decision.

## G1 freeze and execution boundary

G1 is accepted and frozen. Do not rerun it or expand its scope without a demonstrated defect or separately authorized change. The workflow is restricted to genuine software-project development and testing. It is not a creative render service.

GitHub-hosted Actions must not be used as a general-purpose film-rendering farm. The current policy permits only free standard public GitHub-hosted runners and does not authorize paid services, other cloud providers or local/self-hosted rendering. See the [rendering feasibility record](docs/RENDERING-FEASIBILITY-2026-12-16.md).

No main merge, public release, paid infrastructure, external repository write, branch retirement, destructive change, advanced qualification or meta-prompt creation is authorized by this roadmap. `AV-LAW-001` remains unresolved.
