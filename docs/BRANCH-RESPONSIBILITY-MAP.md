# Animolume Studio — Branch Responsibility Map

**Updated:** 2026-12-17  
**Operating rule:** one agent, one active development branch, one sequential lane. No merge to main without explicit owner approval.

## Permanent responsibilities

| Branch | Responsibility | Current state |
|---|---|---|
| main | Curated public studio identity and approved publication information | Unchanged at 9335fdf77d64a466bb684d3ecc84234562f41ade |
| Production-Pipeline | Permanent production-engineering software, schemas, workflows, reusable pipeline contracts and evidence | V20 v0.0.0.1 integrated; head 631e2fb598fdab289948871a27a2e00594ac9256 |
| Production-HQ | Film identities, canonical specifications, production plans and film histories | Established; head f128a36f9f0ac80fddc5bcfd45b6b0af12959e9f |
| Asset-Library | Reusable asset identities, versioning, provenance, validation and promotion | Governance established; head 32d77598ba2a392b9294b55000104fee2a3aad27; zero accepted assets |
| film/AV-0001-the-seedkeeper | The Seedkeeper's film-specific creative specification and future source assets | Nine canonical source documents pinned at source commit 5589a6a6e19e3818b6782d1f1538c43ff6eacaa7 |
| development/v0.0.0.2 | Isolated V20 adaptive-rendering implementation and acceptance candidate | Active candidate; based on exact Production-Pipeline parent 631e2fb598fdab289948871a27a2e00594ac9256; not merged |

## Accepted production history

- G1 accepted candidate: 58a095633ae99b013c0e81da4207cf5c0a35278c. G1 remains frozen.
- V20 v0.0.0.1 was reviewed and merged through PR #5 into Production-Pipeline at merge commit 631e2fb598fdab289948871a27a2e00594ac9256.
- V20 v0.0.0.2 is isolated on development/v0.0.0.2. Its target is Production-Pipeline, not main. It remains subject to exact-candidate review and separate owner approval.
- No main merge, public release, external repository update or asset promotion has occurred in this milestone.

## Rendering and rights boundary

The v0.0.0.2 branch contains the original Blender scene author, independent inspector, adaptive CPU planner, encrypted preview/recovery pipeline and final-profile benchmark. GitHub Actions is restricted to software development/testing: bounded 1920×1080 benchmark samples and a complete encrypted 640×360 preview acceptance workload. Full 1080p film production is disabled on GitHub-hosted Actions. The final film has not been rendered. AV-LAW-001 remains unresolved.

## Dependency pins

- Production-Pipeline baseline: 631e2fb598fdab289948871a27a2e00594ac9256.
- G1 candidate: 58a095633ae99b013c0e81da4207cf5c0a35278c.
- BART source snapshot: fae54ebc84eddf921277b92e5afb9b2305bc9f41.
- Blender: 5.2.5, archive SHA-256 pinned in the render-job manifest.
- FFmpeg: 9.1, LGPL-only/no-external-library build.
- age: 1.4.0, pinned archive SHA-256 in the render-job manifest.

## Change control

Production-HQ owns film records; Asset-Library owns reusable asset governance; Production-Pipeline owns reusable production software; the AV-0001 film branch owns canonical film-specific source. Do not duplicate these responsibilities, silently rewrite historical pins, classify branches without authorization, or merge development work into main.
