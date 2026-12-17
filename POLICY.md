# Production-HQ Policy

## Authority and lifecycle

One agent performs Head → Worker → Validate → Internal Auditor → Head sequentially. Agent autonomy is bounded by approved scope. Planning, implementation, rendering and publication remain distinct authority stages.

## Source-of-truth boundaries

- **Production-HQ** owns permanent film identities, the central film catalog, approved specification baselines and indexes, production plans, approval/status records and meaningful film history.
- **Each film workspace branch** owns the detailed editable creative source documents, native project files, working revisions and execution/validation evidence for that film.
- **Asset-Library** owns reusable asset identities, versions, provenance, validation and promotion records. It does not own film-specific creative direction.
- **Production-Pipeline** owns shared production-engineering capabilities, software contracts and pipeline validation. It does not authorize creative rendering by itself.
- **BART, Provenistem, A.R.C.H and README-HQ** retain their independent responsibilities.

Production-HQ must not copy entire film-workspace documents merely to appear centralized. Instead, `films/AV-####/SPECIFICATION-INDEX.md` records the exact workspace commit and blob IDs for each authoritative source document. This makes the HQ catalog centrally discoverable and reproducible without creating competing copies.

## Film identity and records

Assign one permanent AV-#### identity per film. Never reuse an identity. A film record distinguishes concept approval, specification completion, assets built, rig validated, animatic accepted, render validated, film accepted and published.

A film's HQ index must identify:
- permanent film ID and title;
- authoritative workspace branch and exact snapshot commit;
- exact blob IDs for the creative specification, asset specification, storyboard, animation, scene/camera, production/acceptance and rights records;
- current status and known blockers;
- links to the film's meaningful history.

History records meaningful production events and immutable references. Git commit history remains the complete source-control history; the HQ history ledger is a concise production-facing timeline, not a replacement.

## Cross-branch pins

Use exact commit SHAs for reproducibility. A branch name is a navigational reference, not an immutable dependency pin. The machine-readable `records/PRODUCTION-REGISTER.json` records the latest reconciled snapshots and date. The phase closure record captures the exact cross-branch heads verified at closure.

Historical pins must not be silently rewritten. If a film workspace intentionally retains an older production-engine pin, label it historical and reconcile it through a reviewed update before relying on a newer engine capability.

## Branch authority

Create one independent film branch per authorized film. Preserve history and use exact dependency pins. Main remains a curated public homepage. No main merge, branch retirement, destructive change or publication without explicit owner approval.

## Quality

Technical correctness, artistic quality, cinematic coherence, reproducibility and evidence are separate dimensions. A test pass does not imply artistic acceptance. Record blocked, failed, not tested and not applicable distinctly. A specification is not an asset; a plan is not a render; a render is not an accepted film.

## Rights

Original creative rights remain reserved unless separately and explicitly licensed. No external models, textures, fonts, music, sound effects or other creative assets may be imported without verifying the exact source, rights, license and permitted use, then recording the approval and provenance.

## Simplicity

No database, web application, scheduler, agent swarm, new service or paid infrastructure is introduced by this roadmap. Version-controlled Markdown and JSON are sufficient.
