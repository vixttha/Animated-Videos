# Animated Videos — Production Pipeline

**Permanent V20 production-engineering workspace.** This branch owns the approved master production blueprint, reusable pipeline capabilities, templates, manifests, and G1 engineering evidence. It does not replace the responsibilities of BART, Provenistem, A.R.C.H, README HQ, Production-HQ, Asset-Library, or individual film workspaces.

## Current state

- Owner-approved V20 design: 201 approved decisions; AV-LAW-001 intentionally unresolved.
- G0 applicable prerequisites for the bounded G1 software-pipeline test: closed.
- G1: final authorized run [#49917202081](https://github.com/vixttha/Animated-Videos/actions/runs/49917202081) passed 67 BART tests, 19 PPM/LGPL tests, Blender 5.2.5 verification, signed FFmpeg 9.1 source verification/build, LGPL verification, and PPM decoder presence. It stopped at the PPM smoke command because the null muxer auto-selected disabled `wrapped_avframe`; the already-enabled MPEG-4 encoder was not explicitly selected. No actual BART asset processing, Blender rendering, MP4 encoding, selective recovery, or clean-runner reproduction was reached. The one authorized run is consumed; no further code change or workflow execution is authorized without fresh owner approval.
- The Seedkeeper: first-film concept approved; detailed character and environment specifications remain creative candidates until separately accepted.
- No finished film, production-ready character rig, or G2 rendering authorization is claimed.

## Responsibilities

- `docs/MASTER-PRODUCTION-BLUEPRINT.md` — consolidated V20 architecture.
- `docs/DECISION-REGISTER.json` — all 202 decision identities and traceability mappings.
- `docs/G0-PREREQUISITE-CLOSURE.md` — closed G1 prerequisites and explicit remaining blockers.
- `docs/G1-EXECUTION-SCOPE.md` — exact bounded software integration and regression scope.
- `docs/G1-PPM-REMEDIATION-AUTHORIZATION-2026-12-16.md` — final owner-authorized PPM/FFmpeg remediation and one-run boundary.
- `docs/G1-PPM-REMEDIATION-RESULT-2026-12-16.md` — final run evidence and remaining smoke-test blocker.
- `LICENSE.md` — PolyForm Strict 1.0.0 applies only to original pipeline software on this branch; creative materials remain separately reserved.
- `docs/SEEDKEEPER-CREATIVE-SPEC.md` — first-film creative direction.
- `docs/SEEDKEEPER-ASSET-SPEC.md` — model-ready, proposed asset and rig breakdown.
- `scripts/g1/` — minimal G1 test scripts.
- `.github/workflows/g1-pipeline-smoke.yml` — sequential, single-lane public-runner software test.

## Tool responsibilities

BART is the primary asset-engineering toolkit within its verified capabilities: primitive creation, inspection, conversion, and bounded mesh repair. Blender handles scene construction, rigging, animation, rendering, and operations outside BART's scope. The 24 PNG RGB8 frames remain authoritative. A Python-standard-library converter produces lossless temporary PPM P6 intermediates for FFmpeg's built-in PPM decoder; the intermediates are deleted after encoding. FFmpeg 9.1 is built with `--disable-zlib`, no external codec libraries, and GPL/nonfree components disabled, then assembles and validates the small G1 test video. This is not a final-film delivery decision.

## Execution and safety

The G1 workflow is restricted to software development and testing of this repository's pipeline. It uses one sequential primary job and one clean-reproduction job, one workflow concurrency group, pinned actions and source/tool versions, read-only repository permissions, no secrets, no GPU, no paid infrastructure, no schedule, and no automatic retry. The workflow is not a general-purpose creative render service. GitHub-hosted Actions is not authorized for The Seedkeeper's final creative rendering.

The workflow runs only on a deliberate push to `Production-Pipeline` whose commit message begins `[run-g1]`; documentation-only pushes do not execute it. The active tracking issue is [#2](https://github.com/vixttha/Animated-Videos/issues/2). No main changes, merges, releases, external repository writes, lifecycle operations, extra branches, meta-prompts, or advanced qualification are authorized.

## How to read results

A green workflow is evidence for the bounded G1 test only. It is not proof of character rigging, film readiness, artistic acceptance, G2 infrastructure eligibility, or publication approval. Preserve failures and stop for review rather than silently relaxing acceptance thresholds.
