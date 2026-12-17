# AV-0001 — The Seedkeeper: Canonical Specification Index

**Permanent identity:** AV-0001  
**Film workspace:** `film/AV-0001-the-seedkeeper`  
**Pinned workspace snapshot:** `5589a6a6e19e3818b6782d1f1538c43ff6eacaa7`  
**Specification status:** Preproduction specification complete  
**Visual acceptance:** Pending actual preview review  
**Asset / rig status:** Not built  
**Animatic status:** Not created  
**Rendering status:** Blocked; no compliant creative-render route is authorized  
**Release status:** Not started

This HQ index identifies the authoritative AV-0001 source documents at one immutable film-workspace snapshot. It does not duplicate their content. The film workspace commit and blob IDs below are the reproducibility boundary; a later branch head must not silently replace this snapshot.

## Film identity and approved concept

The Seedkeeper is a quiet six-second, single-shot film. A small mechanical greenhouse caretaker notices a struggling seedling and redirects its maintenance lamp to illuminate it. The approved visual direction is detailed stylized 3D, with a warm, restrained emotional reveal. The film must communicate with sound muted.

## Authoritative source documents

All paths below are resolved at workspace commit `5589a6a6e19e3818b6782d1f1538c43ff6eacaa7`.

| Source path | Exact blob ID | HQ responsibility |
|---|---|---|
| `README.md` | `bf439952242c7401311078c0d5e217cbc43fd2ea` | Film identity, current status and workspace boundaries |
| `docs/CREATIVE-SPEC.md` | `92ef96b83a7b04a26cb38c8de6366366f040c3a7` | Approved concept, story, style and creative acceptance |
| `docs/ASSET-SPECIFICATIONS.md` | `2f2c2a532916f04e63b6cfebd2d8ec175030aec4` | Asset identities, dimensions, construction and dependencies |
| `docs/STORYBOARD.md` | `3b3e75463ea7d487141386785ea463a6c37c0dc7` | Six-second storyboard and animatic review |
| `docs/ANIMATION-BREAKDOWN.md` | `5fcb966ad85dc5b87bb7e5db777563d1e5ff2127` | Key poses, timing and motion acceptance |
| `docs/SCENE-AND-CAMERA-SPEC.md` | `263c0552f907d868b63b0d7f9df9d24297cb51f6` | Scene, camera, lighting and output targets |
| `docs/PRODUCTION-AND-ACCEPTANCE.md` | `b7b3fd13941e12b2955019b39bbf6b9b444e51a8` | Production stages, gates and stop conditions |
| `docs/RIGHTS-REGISTER.md` | `e6b6c6764c9ee155dbde08583ccb6d096e4d8e5a` | Creative rights, source and provenance boundary |
| `records/film.json` | `4abacd25daf6757c5811b01b14ad93b6fb3e4620` | Machine-readable film identity, status and dependency pins |

## Production plan

The production sequence is recorded in `docs/PRODUCTION-AND-ACCEPTANCE.md` and the detailed six-second storyboard/animation plan is in `docs/STORYBOARD.md` and `docs/ANIMATION-BREAKDOWN.md`.

Current state is preproduction-only:
- P0 identity/specification and branch record: recorded.
- P1 detailed preproduction specification: complete; animatic not created.
- P2 rendering feasibility: blocked under the current infrastructure restriction.
- P3–P9: not started or blocked as specified in the film workspace.

## Cross-branch references

| Responsibility | Verified snapshot |
|---|---|
| Production-Pipeline current head at HQ reconciliation | `631e2fb598fdab289948871a27a2e00594ac9256` |
| v0.0.0.1 adapter candidate integrated by that merge | `92decf4d3b9030befe711212b1eec2ef3139f862` |
| G1 accepted candidate | `58a095633ae99b013c0e81da4207cf5c0a35278c` |
| Asset-Library current head at HQ reconciliation | `32d77598ba2a392b9294b55000104fee2a3aad27` |
| BART source snapshot | `fae54ebc84eddf921277b92e5afb9b2305bc9f41` |

### Historical dependency pin — do not silently rewrite

The film workspace's `records/film.json` retains `production_pipeline_pinned_commit` = `8ba8b3903613c64ba705a058af62c877efa39867`. This is a valid earlier immutable pipeline snapshot, not the current Production-Pipeline head. Production-HQ records the current branch head separately. Before any film execution that depends on the v0.0.0.1 adapter, reconcile the film workspace dependency record through a separately reviewed update. This Phase 2 closure does not rewrite the film branch or its historical evidence.

## Rights and acceptance boundary

The film's rights register reserves original creative rights and requires explicit review before any third-party material is introduced. AV-LAW-001 remains unresolved. No model, rig, plant, pot, greenhouse scene, animatic, render preview or finished film exists or is claimed.

## Updating this index

When a reviewed film-workspace update is accepted:
1. fetch the exact new branch commit;
2. verify each source document's blob ID and status;
3. update this index and the production register together;
4. append a dated event to `history/AV-0001.md`;
5. retain the prior snapshot in history rather than overwriting its meaning.
