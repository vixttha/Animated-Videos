# Animolume Studio — Seven-Phase Roadmap Execution

**Revision:** 1.1.0  
**Date:** 2026-12-17  
**Workflow:** one agent; Head → Worker → Validate → Internal Auditor → Head.

## Executive disposition

The studio foundation, Production-HQ, Asset-Library framework and Seedkeeper preproduction specification are complete. V20 v0.0.0.2 now has a working Blender scene author, independent inspector, adaptive CPU planner, encryption, recovery and media-validation implementation. The 1080p benchmark passes within the storage budget. The full encrypted preview acceptance smoke passed on the previous candidate; the corrected preview-output name is being rerun on the current candidate. The complete final film remains blocked: GitHub Actions is limited to software development/testing and is not enabled as a full-film render service, while no other zero-cost execution route has been authorized.

| Phase | Scope | Result |
|---|---|---|
| 1 | Consolidate foundation | COMPLETE — G1 freeze, blueprint revision 3, branch map and decision preservation |
| 2 | Establish Production-HQ | COMPLETE — branch, film register, roadmap, record, template and policy |
| 3 | Establish Asset-Library | COMPLETE — governance framework; catalog intentionally empty |
| 4 | Prepare The Seedkeeper | COMPLETE — independent film workspace and full preproduction specification |
| 5 | Resolve rendering | IMPLEMENTATION ADVANCED — 1080p sample benchmark passes; full 144-frame preview acceptance pending; full final-film rendering remains gated |
| 6 | First actual film | BLOCKED — no complete final film has been rendered or authorized |
| 7 | Reusable production system | FOUNDATION COMPLETE; asset promotion pending real validated assets |

## Phase 1 — Foundation

G1 is accepted at candidate `58a095633ae99b013c0e81da4207cf5c0a35278c`. Workflow #49920702717 passed both primary and independent fresh-runner jobs; all 18 criteria passed. G1 is frozen. Main remains at `9335fdf77d64a466bb684d3ecc84234562f41ade`. The 202 decision identities remain preserved: 201 approved, AV-LAW-001 unresolved. PolyForm Strict scope is unchanged.

## Phase 2 — Production-HQ

Established from the exact main baseline. It contains the film register, roadmap, machine-readable production register, film template, policy and rights boundary. It does not duplicate the pipeline or asset files.

## Phase 3 — Asset-Library

Established from the exact main baseline. Its schema and template cover identity, version, native source/hash, provenance, rights, pinned dependencies, technical and artistic validation, compatibility, previews and lifecycle. The catalog contains **zero assets**, intentionally.

## Phase 4 — The Seedkeeper

Established `film/AV-0001-the-seedkeeper`. Completed the caretaker design, rigid rig hierarchy, seedling, pot, greenhouse, palette, one-shot camera/lighting, six-second 144-frame storyboard, animation breakdown, rights register and production acceptance gates.

The concept and high-level style are owner-approved. Detailed implementation choices are agent-established within that scope. Final visual acceptance requires real previews. No 3D asset or animatic has been created.

## Phase 5 — Resolve rendering

V20 v0.0.0.2 is implemented on the existing development branch from the exact Production-Pipeline baseline. The scene author and independent inspector pass on the benchmark runner. Cycles CPU is verified; Eevee Next is unavailable in the headless runner. The denoised 1080p benchmark uses 16 samples, three representative frames and a conservative 157.07 MiB estimate for all 144 frames. The adaptive plan selects three workers, each with 48 frames.

The full preview acceptance workflow exercises all 144 frames, deliberate corruption, selective recovery, encrypted artifacts, FFmpeg assembly, full decode and fresh-runner reproduction. It passed on run 49985443206; the corrected preview.mp4.age output name must pass on the current candidate. The preview workflow is manual, owner-authorized and fail-closed.

GitHub Actions is limited to development/testing of Animolume Studio's own software: a bounded 1080p benchmark and a full 640×360 preview acceptance test. It is not enabled for full 1080p film production. No paid, alternative-cloud, local or self-hosted compute is authorized. AV-LAW-001 remains unresolved.

## Phase 6 — First actual film

Still blocked. A compliant zero-cost execution route for the complete final film and resolution of AV-LAW-001 are prerequisites. Once authorized, proceed through proxy blockout, animatic, asset construction, rigging, animation, preview review, final rendering and delivery validation. Do not describe the acceptance preview as the completed film.

## Phase 7 — Reusable system

Production-HQ, Asset-Library and Production-Pipeline now have distinct responsibilities. G1 evidence is preserved. The README-HQ workspace also retains five project-specific combinations of 57 distinct techniques each, pinned to README Technique Library v0.1.11 at commit `792c4647fe7746206acf68627e82adaff1af7013`. These are proposals, not evidence of implementation. No creative asset is eligible for promotion because none has been built and accepted.

## Remaining blockers

- AV-LAW-001 remains unresolved by owner instruction.
- Phase 5 needs an explicit change to at least one infrastructure constraint.
- Film distribution rights remain unselected; creative works remain reserved.
- No main merge, release, paid/alternative compute, external asset, extra branch, advanced qualification or meta-prompt is authorized.
