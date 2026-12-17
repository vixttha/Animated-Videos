# Animated Videos — Seven-Phase Roadmap

**Roadmap revision:** 1.1.0  
**Last reconciled:** 2026-12-17

| Phase | Scope | Status | Exit condition |
|---|---|---|---|
| 1. Consolidate foundation | Freeze G1, reconcile docs, branch map and open architecture decisions | COMPLETE | G1 freeze and foundation records preserved; v0.0.0.1 production adapter integrated into Production-Pipeline at `631e2fb598fdab289948871a27a2e00594ac9256` |
| 2. Establish Production-HQ | Film identities, approved specification indexes, production plans, approvals and histories | COMPLETE — audited and reconciled | HQ branch, catalog, machine-readable register, template, policies, AV-0001 specification index, film history and closure evidence committed; exact cross-branch pins verified |
| 3. Establish Asset-Library | Asset identity, versions, provenance, validation and promotion | COMPLETE — framework only | Branch, catalog, schema, template and policy committed; catalog intentionally empty |
| 4. Prepare The Seedkeeper | Complete creative and technical preproduction specifications | COMPLETE — specification only | Film workspace, robot/plant/pot/environment specs, storyboard, animation, camera, rights and gates committed |
| 5. Resolve rendering | Establish and test a compliant creative-render route | BLOCKED after feasibility review | An authorized route must satisfy infrastructure policy, cost, rights, resource and reproducibility constraints |
| 6. First actual film | Build assets and rig, animate, render previews, review, correct and deliver | BLOCKED by Phase 5 | Actual validated assets, full playback, approved render, final encode and preserved source/evidence |
| 7. Reusable production system | Promote reusable assets, techniques, evidence and lessons | FOUNDATION COMPLETE; asset promotion pending | At least one accepted reusable asset/capability with rights, compatibility, validation and reproduction evidence |

## Execution order and boundaries

1. Phase 1 is closed. G1 is frozen as accepted. Its acceptance remains branch-level; no main merge or release is implied. The separate v0.0.0.1 production adapter is now integrated into Production-Pipeline; its dispatch gate remains fail-closed.
2. Production-HQ and Asset-Library are independent branches created from the same exact main baseline. They do not copy or duplicate the production engine.
3. Production-HQ is the central index and authority record for film identity, approved specification snapshots, plans, approvals, status and history. Detailed editable specifications and evidence remain on each film workspace branch and are pinned by exact commit and blob IDs.
4. The Seedkeeper has its own film branch and permanent identity. Its preproduction specification is complete, but no model, rig, scene or animatic exists yet.
5. Phase 5 feasibility research is complete. Under the current cloud-only rule, free standard public GitHub-hosted runners are the only authorized compute. GitHub's terms restrict hosted-runner activity to the associated software project's production, testing, deployment or publication. A creative film render is not treated as a pipeline software test. No other cloud provider, paid service or self-hosted/local machine is authorized. Therefore no compliant creative render route is currently available.
6. Phase 6 cannot start its render-dependent work until Phase 5 is resolved. Do not use Actions to render the film, do not silently use local hardware and do not sign up for another provider.
7. Phase 7's catalog and governance foundation are complete. No asset may be promoted until Phase 6 creates and validates one.

## Current unresolved architecture decision

`AV-LAW-001` — Category 1 Q1, permanent production architecture — remains intentionally unresolved. The existing branch separation and V20 responsibilities are implemented as approved, but no custom replacement answer is invented. Do not make a permanent architecture decision that depends on this unresolved law.

## Next permissible work

- Maintain the accepted G1 baseline without unnecessary reruns.
- Maintain exact cross-branch pins and film history as work is accepted.
- Keep asset catalog empty until real assets pass gates.
- Preserve evidence and update the rendering feasibility record if an eligible route becomes available.
- No merge, publication, paid infrastructure, alternate compute or external asset use without the applicable authorization.

## Existing reusable technique combinations

The README-HQ project workspace already preserves five ordered, project-specific combinations. Each contains 57 distinct technique IDs, for 285 technique placements across five designs. They are proposals, not proof that every technique is implemented or appropriate.

- Workspace: [README-HQ combinations](https://github.com/vixttha/Animated-Videos/tree/README-HQ/workspace/v0.0.1/combinations).
- Selection manifest: `workspace/v0.0.1/combinations/SELECTIONS.json`.
- Pinned upstream library: `vixttha/README-HQ`, branch `README-Technique-Library`, version `v0.1.11`, commit `792c4647fe7746206acf68627e82adaff1af7013`.
- The five designs are Studio identity & first production; Asset and rig production; Cloud rendering & video delivery; Branch-native studio continuity; Evidence, rights & public trust.
- The pinned library README reports 1,000 retained technique IDs (997 active, 3 retired), 107 combinations and 31 presets.

Use the combinations selectively. Conditional rendering and production techniques remain deferred until the corresponding capability is authorized and verified. Do not copy the entire technique library into this repository or claim the 285 placements are all implemented.
