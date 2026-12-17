# Animolume Studio — V20 Master Production Blueprint

**Revision 4 — 2026-12-17**  
**Status:** G1 accepted and frozen; V20 v0.0.0.1 integrated into Production-Pipeline; Production-HQ, Asset-Library and AV-0001 preproduction established; V20 v0.0.0.2 rendering software implemented with 1080p sample feasibility passed. Full preview acceptance passed on the previous candidate; corrected output-name rerun and a policy-compliant final-film execution route remain outstanding.

## 1. Authority and preserved decisions

Preserve all 190 original decisions and 12 reconciliation decisions as 202 unique records: 201 approved and one intentionally unresolved. `AV-LAW-001` is Category 1 Q1, where the owner selected “E. Custom decision” and later directed “Keep unresolved.” Do not invent or infer the missing custom architecture decision. Category 1 Q2–Q15 are now transcribed from the original owner message in the conversation.

One agent performs Head → Worker → Validate → Internal Auditor → Head. These are sequential responsibilities, not separate agents. Preserve the owner's model ceiling and prohibition on advanced qualification, the rule against unapproved meta-prompts, free standard public GitHub-hosted runners only, no paid or alternative infrastructure, no unauthorized upstream modifications, and no main integration without explicit approval.

## 2. Permanent repository responsibilities

- `main`: curated public studio homepage and approved publication information.
- `BART`: pinned asset-engineering toolkit source snapshot.
- `Provenistem`: project ideas and feature catalog.
- `A.R.C.H`: repository branch library and workspace coordination; not a scheduler.
- `README-HQ`: documentation design and history.
- `Production-Pipeline`: permanent production-engineering workspace, reusable capabilities, templates, manifests, and pipeline evidence. Created from main baseline `9335fdf77d64a466bb684d3ecc84234562f41ade`.
- `Production-HQ`: established from main baseline `9335fdf77d64a466bb684d3ecc84234562f41ade`; owns film identities, creative specifications, production plans and history. Current head at roadmap registration: `d6a2acce2fb6f68fe9ddb5a5e404b25a9b3d3dd7`.
- `Asset-Library`: established from the same main baseline; owns reusable asset identities, versions, provenance, validation and promotion. Current head: `32d77598ba2a392b9294b55000104fee2a3aad27`; catalog intentionally empty.
- `film/AV-0001-the-seedkeeper`: established from the same main baseline; owns AV-0001 film-specific specifications and future source assets. Specification commit: `1dd87982222cd088be12aeb55af7058ae7e2b527`.
- Individual film branches: created only under explicit roadmap or film authorization; AV-0001 is the only film workspace established so far.

No responsibilities are duplicated or wholesale merged. Tool source snapshots are pinned independently; only necessary components are used in each production.

## 3. Eight logical operating domains

D1 governance; D2 planning; D3 asset engineering; D4 performance; D5 cinematic construction; D6 rendering; D7 quality; D8 continuity. These are responsibility groupings within one agent, not separate agents or services.

## 4. Twelve shared mechanisms

M01 authority management; M02 production specification; M03 capability selection; M04 identity and versioning; M05 dependencies; M06 provenance; M07 progressive refinement; M08 production execution; M09 rendering/recovery; M10 quality; M11 evidence/preservation; M12 promotion/improvement. Mapping in the decision register is administrative traceability, not additional owner law.

## 5. Six logical record families

Production, capability, asset, scene/shot, execution, and validation. Use proportional shared structures and explicit references. Avoid unnecessary schema duplication, databases, dashboards, schedulers, or services.

## 6. Production lifecycle

P0 authorization; P1 creative preproduction; P2 preparation and feasibility; P3 assets; P4 rigging/animation; P5 cinematic assembly; P6 previews/benchmarks; P7 authorized final rendering; P8 acceptance/preservation; P9 lessons/reuse. Material creative changes, exceptions, resource expansion, publication, branch lifecycle changes, upgrades, and main integration remain owner decisions.

## 7. Quality architecture

Five complementary pillars: technical integrity, artistic quality, cinematic coherence, reproducibility/recovery, and evidence/provenance. Eight overarching gates: QA1 requirements/authority; QA2 assets; QA3 motion; QA4 cinematic readiness; QA5 rendering/delivery; QA6 evidence/reproduction; QA7 internal audit; QA8 final acceptance. Preserve specialized asset, rig, cinematic, and render checklists from the original 190 decisions. Non-applicability must be justified; it is not a pass.

## 8. Product responsibilities

BART performs only its verified operations: primitive creation, read-only inspection, conversion, and bounded mesh repair. It is not a character generator, rigging system, or complete film pipeline. Blender performs remaining modeling, materials, rigging, animation, scenes, camera, lighting, and rendering. FFmpeg handles ordered frame assembly and media inspection. Provenistem, A.R.C.H, and README HQ are consulted for their own independent responsibilities; they are not mandatory runtime dependencies in every job.

## 9. G0/G1/G2 and rendering boundaries

- G0: consolidated design and applicable prerequisites. Applicable G1 prerequisites are closed in G0-PREREQUISITE-CLOSURE.md.
- G1: accepted and frozen software development/regression foundation using the one-second rotating-cube fixture. It is not a creative film.
- G2: The Seedkeeper's nine canonical preproduction documents remain authoritative on film/AV-0001-the-seedkeeper. V20 v0.0.0.2 adds an original Blender authoring worker and independent scene inspector; the generated scene is an ephemeral acceptance-test input, not an accepted or promoted Asset-Library item.
- V20 v0.0.0.2: the 1080p Cycles CPU benchmark passes with 16 samples and denoising; conservative frame-set storage is within the project budget. The full 144-frame 640×360 preview acceptance smoke passed on run 49985443206; the corrected preview.mp4.age output name is being rerun on the current candidate. No full 144-frame 1080p film has been rendered.
- GitHub Actions is restricted to software CI, bounded 1080p benchmark samples and the complete encrypted preview acceptance workload. The manual workflow is preview-only. Full 1080p film production is not enabled on GitHub-hosted Actions. See docs/OWNER-AUTHORIZATION-ADDENDUM-2026-12-17.md and the rendering decision.
- AV-LAW-001 remains unresolved. No final film release, external creative assets or public creative artifacts are authorized.

- G3+: production-driven improvements only after demonstrated needs. Asset-Library governance exists, but no asset is eligible for promotion until a real asset passes all required technical and artistic gates.

## 10. Approval record

On 2026-12-16 the owner approved the foundation and the seven-phase studio roadmap. The owner later explicitly approved V20 v0.0.0.2, Option C — Adaptive Rendering, and its eight implementation objectives, on the exact Production-Pipeline baseline 631e2fb598fdab289948871a27a2e00594ac9256. The approval authorizes the separate development/v0.0.0.2 candidate and its bounded first-party software acceptance tests; it does not authorize a full final-film render on GitHub Actions, a paid/alternative provider, a main merge or a public release. The 2026-12-17 authorization addendum records this narrower execution boundary. G1 remains tracked in issue #2; V20 v0.0.0.2 is tracked in issue #6.
