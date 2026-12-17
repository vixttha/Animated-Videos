# Animated Videos — Production HQ

**Branch:** `Production-HQ`  
**Purpose:** Central source of truth for film identities, approved specification baselines, production plans, approvals, status and histories.

Production-HQ coordinates film work. It does not replace the technical responsibilities of Production-Pipeline, the reusable asset records in Asset-Library, BART, Provenistem, A.R.C.H or README-HQ.

## Current studio state

- G1 software-pipeline milestone remains accepted 18/18 on `Production-Pipeline` and is frozen.
- V20 v0.0.0.1 — Autonomous Production Adapter is integrated into `Production-Pipeline` at merge commit `631e2fb598fdab289948871a27a2e00594ac9256`, integrating approved candidate `92decf4d3b9030befe711212b1eec2ef3139f862`.
- The adapter validates production-job contracts, deterministic dry-run plans and read-only recovery plans. Its execution gate remains fail-closed; it does not authorize or perform creative rendering.
- Production-HQ and Asset-Library remain independent branches based on main baseline `9335fdf77d64a466bb684d3ecc84234562f41ade`.
- First film: AV-0001 — The Seedkeeper. Concept approved; preproduction specification complete.
- No production 3D asset, rig, animatic, creative preview or finished film is claimed.
- Creative rendering remains blocked under the current cloud-only/free-public-GitHub-runner-only restriction.

## Studio records

- `catalog/FILM-REGISTER.md`: permanent film identities and current statuses.
- `catalog/PRODUCTION-ROADMAP.md`: seven-phase roadmap and blockers.
- `films/AV-0001/SPECIFICATION-INDEX.md`: canonical index of the exact approved Seedkeeper specification snapshot.
- `history/AV-0001.md`: significant film history with immutable commit references.
- `records/PRODUCTION-REGISTER.json`: machine-readable branch, film and milestone pins.
- `records/PHASE-2-CLOSURE.md`: Phase 2 acceptance and preservation record.
- `records/PROPOSED-STUDIO-NAME.md`: preliminary brand-name screening; no name is legally cleared or adopted.
- `templates/FILM-SPEC-TEMPLATE.md`: minimal starting point for future films.
- `POLICY.md`: authority, branch, approval and record rules.
- `RIGHTS-AND-LICENSING.md`: rights boundary.

## Reusable technique reference

The README-HQ workspace preserves five project-specific combinations of 57 distinct techniques each: studio-first, asset-rig, render-delivery, branch-continuity and evidence-rights. They are proposals, not claims that all techniques are implemented. Their selection manifest pins the separate `vixttha/README-HQ` `README-Technique-Library` v0.1.11 at commit `792c4647fe7746206acf68627e82adaff1af7013`.

## Branch directory

| Branch | Responsibility |
|---|---|
| `main` | Curated public studio homepage |
| `Production-Pipeline` | Technical production engine and G1 evidence |
| `Production-HQ` | Film catalog, approved specification indexes, production plans and history |
| `Asset-Library` | Reusable asset identities, versions and validation records |
| `film/AV-0001-the-seedkeeper` | Independent AV-0001 production workspace and detailed source specifications |
| `BART` | Asset-engineering toolkit source snapshot |
| `Provenistem` | Idea and feature catalog |
| `A.R.C.H` | Branch library and workspace coordination |
| `README-HQ` | Documentation design and history |

## Current verified references — 2026-12-17

| Responsibility | Exact verified commit |
|---|---|
| `main` | `9335fdf77d64a466bb684d3ecc84234562f41ade` |
| `Production-Pipeline` | `631e2fb598fdab289948871a27a2e00594ac9256` |
| v0.0.0.1 approved candidate | `92decf4d3b9030befe711212b1eec2ef3139f862` |
| `Asset-Library` | `32d77598ba2a392b9294b55000104fee2a3aad27` |
| AV-0001 film workspace | `5589a6a6e19e3818b6782d1f1538c43ff6eacaa7` |
| BART source snapshot | `fae54ebc84eddf921277b92e5afb9b2305bc9f41` |

The establishment pins below are historical records and are intentionally retained. Current references are maintained separately. Never treat a floating branch name as reproducibility evidence.

## Pinned references at establishment

- Main baseline: `9335fdf77d64a466bb684d3ecc84234562f41ade`.
- Production-Pipeline G1 accepted candidate: `58a095633ae99b013c0e81da4207cf5c0a35278c`.
- Production-Pipeline acceptance documentation head at establishment: `887660fb4f31823434a510f187f44db4b3819d15`.
- Asset-Library initial record: `e913829a45c4eb4f8a4203e9d35f0b705aa7d43a`.
- AV-0001 initial specification-completion commit: `1dd87982222cd088be12aeb55af7058ae7e2b527`.
- BART source snapshot: `fae54ebc84eddf921277b92e5afb9b2305bc9f41`.

## Current production boundary

Do not start creative rendering until an authorized route is established and benchmarked. Keep the asset catalog empty until real assets pass the required rights, technical and artistic gates. No main merge, publication, paid infrastructure, alternative compute or external creative asset use is implied by this branch.

