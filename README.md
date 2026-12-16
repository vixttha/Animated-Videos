# Animated Videos — Production HQ

**Branch:** `Production-HQ`  
**Purpose:** Central source of truth for film identities, creative specifications, production plans, approvals, status and histories.

Production-HQ coordinates film work. It does not replace the technical responsibilities of Production-Pipeline, the asset records in Asset-Library, BART, Provenistem, A.R.C.H or README-HQ.

## Current studio state

- G1 software-pipeline milestone: accepted 18/18 on `Production-Pipeline`.
- G1 is frozen as accepted; no new G1 work is planned unless a defect or approved change is demonstrated.
- Production-HQ and Asset-Library branches are established from main baseline `9335fdf77d64a466bb684d3ecc84234562f41ade`.
- First film: AV-0001 — The Seedkeeper. Concept approved; preproduction specification complete.
- No production 3D asset, rig, animatic, creative preview or finished film is claimed.
- Creative rendering is blocked under the current cloud-only/free-public-GitHub-runner-only restriction.

## Studio records

- `catalog/FILM-REGISTER.md`: film identities and current statuses.
- `catalog/PRODUCTION-ROADMAP.md`: seven-phase roadmap and blockers.
- `records/PRODUCTION-REGISTER.json`: machine-readable branch and milestone pins.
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
| `Production-HQ` | Film catalog, creative decisions and production history |
| `Asset-Library` | Reusable asset identities, versions and validation records |
| `film/AV-0001-the-seedkeeper` | Independent AV-0001 production workspace |
| `BART` | Asset-engineering toolkit source snapshot |
| `Provenistem` | Idea and feature catalog |
| `A.R.C.H` | Branch library and workspace coordination |
| `README-HQ` | Documentation design and history |

## Pinned references at establishment

- Main baseline: `9335fdf77d64a466bb684d3ecc84234562f41ade`.
- Production-Pipeline G1 accepted candidate: `58a095633ae99b013c0e81da4207cf5c0a35278c`.
- Production-Pipeline acceptance documentation head at establishment: `887660fb4f31823434a510f187f44db4b3819d15`.
- Asset-Library initial record: `e913829a45c4eb4f8a4203e9d35f0b705aa7d43a`.
- AV-0001 specification record: `1dd87982222cd088be12aeb55af7058ae7e2b527`.
- BART source snapshot: `fae54ebc84eddf921277b92e5afb9b2305bc9f41`.

Update pins only through reviewed records. Do not rely on floating branch names as reproducibility evidence.

## Current next action

Do not start final creative rendering until an authorized route is established and benchmarked. The next allowed work is specification refinement, rights/record preparation and rendering feasibility under the existing infrastructure law.
