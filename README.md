# Animated Videos — Production Pipeline

**Permanent V20 production-engineering workspace.** This branch owns shared production-engineering capabilities, templates, manifests and software-pipeline evidence. It is not the film catalog, asset catalog or public studio homepage.

## Current state — 2026-12-16

- V20 decision register: 202 unique records; 201 approved and AV-LAW-001 intentionally unresolved.
- G1: **ACCEPTED AND FROZEN** — workflow #49920702717, accepted candidate 58a095633ae99b013c0e81da4207cf5c0a35278c, 18/18 criteria passed, primary and independent fresh-runner jobs passed.
- Phase 1 foundation consolidation: complete.
- Phase 2 Production-HQ: established.
- Phase 3 Asset-Library: established; catalog intentionally empty.
- Phase 4 The Seedkeeper: complete preproduction specification on its own film branch; no production assets or animatic built.
- Phase 5 rendering: feasibility research complete; no compliant creative-render route exists under current restrictions.
- Phase 6 first film: blocked by Phase 5.
- Phase 7 reusable system: governance foundation established; no asset promotion yet.
- **v0.0.0.1:** autonomous production adapter implemented on development/v0.0.0.1; software-only CI passed, 18-criterion branch acceptance completed, merge review pending. This is a dry-run software milestone, not a render authorization.
- main remains unchanged at 9335fdf77d64a466bb684d3ecc84234562f41ade.

## Branch responsibilities

- main: curated public studio homepage.
- Production-Pipeline: technical production engine, shared capabilities, G1 software tests/evidence and production job contract.
- Production-HQ: film identities, creative specifications, production plans and histories.
- Asset-Library: reusable asset identities, versions, provenance, validation and promotion records.
- film/AV-0001-the-seedkeeper: AV-0001 film-specific source and production records.
- development/v0.0.0.1: isolated implementation branch for the autonomous production adapter; review target is Production-Pipeline.
- BART: asset-engineering toolkit source snapshot.
- Provenistem: ideas and feature catalog.
- A.R.C.H: branch library and workspace coordination.
- README-HQ: documentation design and history.

See docs/BRANCH-RESPONSIBILITY-MAP.md and docs/ROADMAP-EXECUTION-2026-12-16.md.

## Engineering records

- docs/MASTER-PRODUCTION-BLUEPRINT.md: consolidated V20 architecture.
- docs/DECISION-REGISTER.json: 202 decision identities and traceability mappings.
- docs/G0-PREREQUISITE-CLOSURE.md: G1 prerequisites and roadmap update.
- docs/G1-EXECUTION-SCOPE.md: bounded G1 software test.
- docs/G1-ACCEPTANCE-2026-12-16.md: final 18-criterion acceptance and internal audit.
- docs/G1-FREEZE-2026-12-16.md: frozen G1 baseline and change-control rule.
- docs/RENDERING-FEASIBILITY-2026-12-16.md: verified rendering-policy finding and blocker.
- docs/ROADMAP-EXECUTION-2026-12-16.md: status and exit conditions for all seven phases.
- docs/BRANCH-RESPONSIBILITY-MAP.md: exact permanent branch roles and pinned revisions.
- docs/V0.0.0.1-IMPLEMENTATION.md: job contract, AV-0001 manifest, planner and operating boundary.
- docs/V0.0.0.1-ACCEPTANCE.md: 18-criterion milestone acceptance record.
- docs/V0.0.0.1-INTERNAL-AUDIT.md: same-agent adversarial audit.
- schemas/production/production-job.schema.json and schemas/production/frame-inventory.schema.json: reusable job and read-only frame-inventory schemas.
- production/jobs/AV-0001-the-seedkeeper.json: pinned AV-0001 production job.
- scripts/production/job_contract.py: dependency-free validator and dry-run planner.
- tests/production/: synthetic contract and safety regression tests.

## Production job adapter v0.0.0.1

The adapter connects the approved Seedkeeper specification to a deterministic 144-frame plan. It defines a 640×360 preview profile and a 1920×1080 final target, both at 24 FPS. It can validate a read-only frame inventory and distinguish retained, missing and invalid frames. It does not create or modify frames.

    python scripts/production/job_contract.py validate
    python scripts/production/job_contract.py plan --profile both
    python scripts/production/job_contract.py plan --profile preview --inventory path/to/preview-inventory.json

The execution gate is intentionally fail-closed. The planner has no render/dispatch command. GitHub Actions runs software compilation and synthetic tests only; it does not run Blender, FFmpeg, creative asset generation or film rendering.

## Tool responsibilities

BART is used only within verified capabilities: primitive creation, read-only inspection, conversion and bounded mesh repair. Blender handles custom modeling, materials, rigging, animation, scenes, camera, lighting and rendering after an authorized worker exists. FFmpeg handles ordered frame assembly and media inspection. G1's PPM intermediary and LGPL verification are part of the frozen software regression pipeline; they are not a final-film delivery decision.

## G1 freeze and production boundary

G1 is accepted and frozen. Do not rerun it or expand its scope without a demonstrated defect and separate authorization. The G1 workflow is restricted to genuine software-project development and testing. It is not a creative render service.

The current project rules permit only free standard public GitHub-hosted runners for software development/testing. They do not authorize creative rendering on GitHub Actions, paid services, other cloud providers or local/self-hosted rendering. Unreleased creative assets and source files must remain private and must not be committed to this public repository.

## Licensing and rights

LICENSE.md applies PolyForm Strict 1.0.0 to the original pipeline software, v0.0.0.1 validator/tests/schema and their software-only workflows as precisely scoped in that file. It does not license creative materials. All rights remain reserved in original films, scripts for films, characters, concept art, Blender scenes, models, textures, audio and other creative assets unless separately labeled otherwise. Third-party components retain their own licenses and notices.

No main merge, public release, paid infrastructure, external repository write, branch retirement, destructive change, advanced qualification or meta-prompt creation is authorized by this milestone. AV-LAW-001 remains unresolved.
