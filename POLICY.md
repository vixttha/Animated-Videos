# Production-HQ Policy

## Authority and lifecycle

One agent performs Head → Worker → Validate → Internal Auditor → Head sequentially. Agent autonomy is bounded by approved scope. Planning, implementation, rendering and publication remain distinct authority stages.

## Source of truth

- Production-HQ owns film identity, creative specifications, production status and film history.
- Each film branch owns its film-specific source files and evidence.
- Asset-Library owns reusable asset records and exact versions.
- Production-Pipeline owns shared engineering capabilities, templates and pipeline validation.
- BART, Provenistem, A.R.C.H and README-HQ retain their independent responsibilities.

Do not duplicate entire records across branches. Use exact commit pins and links.

## Film identity and records

Assign one permanent AV-#### identity per film. Never reuse an identity. A film record distinguishes concept approval, specification completion, assets built, rig validated, animatic accepted, render validated, film accepted and published.

## Branch authority

Create one independent film branch per authorized film. Preserve history and use exact dependency pins. Main remains a curated public homepage. No main merge, branch retirement, destructive change or publication without explicit owner approval.

## Quality

Technical correctness, artistic quality, cinematic coherence, reproducibility and evidence are separate dimensions. A test pass does not imply artistic acceptance. Record blocked, failed, not tested and not applicable distinctly.

## Simplicity

No database, web application, scheduler, agent swarm, new service or paid infrastructure is introduced by this roadmap. Version-controlled Markdown and JSON are sufficient.
