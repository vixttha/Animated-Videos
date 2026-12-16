# AV-0001 — Production Stages and Acceptance

## Stage sequence

| Stage | Work | Exit evidence |
|---|---|---|
| P0 | Confirm identity, scope, rights and execution authority | Film record and pinned dependencies |
| P1 | Creative and storyboard preproduction | Accepted creative specification and animatic |
| P2 | Rendering feasibility | Authorized route, benchmark, resource budget and recovery method |
| P3 | Asset construction | Native editable assets, asset manifests and technical/artistic checks |
| P4 | Rigging and animation | Rig validation, complete 144-frame playback and contact checks |
| P5 | Scene and cinematic assembly | Camera, lighting, continuity and preview acceptance |
| P6 | Preview and representative benchmark | Visual review and measured render budget |
| P7 | Final rendering | Complete frames and checksums from authorized infrastructure |
| P8 | Video assembly and acceptance | Metadata, full decode, complete playback, source/evidence preservation |
| P9 | Lessons and reuse | Reviewed reusable assets/capabilities and updated production record |

## Current gate status

- P0: specification and branch identity recorded.
- P1: specification completed; actual animatic not yet created.
- P2: BLOCKED. No infrastructure currently satisfies the owner's cloud-only, free standard public GitHub-hosted-runner-only restriction for general creative rendering.
- P3–P9: not started or blocked by P2, as applicable.

## Non-negotiable acceptance

- Technical correctness and artistic quality are separate acceptance dimensions.
- A passing automated check does not imply artistic acceptance.
- Full playback and visual inspection are required.
- All frames must have expected identity, dimensions, decoding and checksums.
- Final video must pass metadata inspection and full decode, then receive complete playback review.
- Preserve editable native source files, dependencies, settings, manifests, source references and evidence.
- No unlicensed external asset, font, texture, sound or music may enter production.
- No asset may be promoted to Asset-Library without rights, technical and artistic validation plus reviewed promotion evidence.

## Stop conditions

Stop if rights are uncertain, the authorized rendering route is unavailable, resource limits are exceeded, a required validation gate fails, or a material creative change is needed. Preserve the last verified checkpoint. Do not silently change quality thresholds or infrastructure.
