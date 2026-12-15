# Animated Videos

**Original 3D films, made with BART and Blender.**

Animated Videos is an independent creative production workspace for developing characters, creatures, props, environments and animated films. We use [BART — Blender-Agent Refinement Toolkit](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit) for asset engineering and Blender for the wider production process.

> **Production status:** Foundation established. No finished film, production-ready rig or validated render pipeline yet. This is the proposed README v0.0.1, not a film or BART release.

[Explore the production plan](#production-plan) · [Find the tool branches](#branch-directory) · [Review evidence](#verified-foundation) · [Asset rights](#asset-rights-and-public-visibility)

## Start here

Explore the [initial ideas](https://github.com/vixttha/Animated-Videos/blob/Provenistem/ideas/INDEX.md) and [proposed features](https://github.com/vixttha/Animated-Videos/blob/Provenistem/features/INDEX.md) to understand the studio direction. The first useful outcome is a clear understanding of what is planned, what is already present, and which decision comes next.

| Reader | Where to go |
| --- | --- |
| Viewer | This page; no completed film is available yet. |
| Creator | [BART documentation](https://github.com/vixttha/Animated-Videos/blob/BART/README.md) for current asset capabilities and prerequisites. |
| Maintainer or agent | [Branch directory](#branch-directory), [A.R.C.H library](https://github.com/vixttha/Animated-Videos/tree/A.R.C.H) and the catalog. |
| Documentation reviewer | [README v0.0.1 workspace](https://github.com/vixttha/Animated-Videos/tree/README-HQ/workspace/v0.0.1). |

## Production plan

```text
Concept → Storyboard → 3D assets → Refinement → Rigging
        → Animation → Scenes & cameras → Frames → Video → Review
```

Each authorized film is intended to have a distinct production branch. Preserve original assets and record their sources, rights, dependencies and validation results. Start with a bounded feasibility pilot before committing to a longer production.

| Stage | Planned output | Current scope |
| --- | --- | --- |
| Concept | Story, characters, scenes and shot list | Proposal; first film not selected |
| Asset engineering | Models and validated mesh transformations | BART source present; fresh project trials pending |
| Rigging and animation | Rig controls, deformation checks and clips | Planned Blender work; not a current BART capability claim |
| Cinematic production | Materials, lights, cameras and scenes | Planned |
| Rendering and delivery | Frame batches, checksums and encoded video | Planned public CPU runner benchmark and encoding |
| Review and preservation | Technical and visual review, source references and final output | Planned |

BART's documented operations are primitive creation, inspection, conversion and bounded mesh repair. It does not establish a complete rigging or video pipeline. Reviewed Blender scripts will be evaluated separately. See [BART's scope and roadmap](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/blob/e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb/docs/ROADMAP.md).

## Branch directory

Independent branch tools keep distinct responsibilities and version lines; they are not mandatory runtime dependencies or merged wholesale into film source.

| Branch | Responsibility | Baseline |
| --- | --- | --- |
| [main](https://github.com/vixttha/Animated-Videos/tree/main) | Published project identity | Foundation |
| [BART](https://github.com/vixttha/Animated-Videos/tree/BART) | Asset engineering | v0.0.3.4 development checkpoint; package 0.0.3 |
| [Provenistem](https://github.com/vixttha/Animated-Videos/tree/Provenistem) | Ideas and features | Official v0.0.2.32 |
| [A.R.C.H](https://github.com/vixttha/Animated-Videos/tree/A.R.C.H) | Repository library and workspace coordination | v0.0.1.4 integrated candidate |
| [README-HQ](https://github.com/vixttha/Animated-Videos/tree/README-HQ) | Documentation design and history | v0.0.7.9 candidate; distribution v0.0.7 |

The [actual branch list](https://github.com/vixttha/Animated-Videos/branches) is authoritative for visible refs. The owner decides production scope and publication; branch presence does not grant execution or merge authority.

## Verified foundation

| Claim | Evidence | Limit |
| --- | --- | --- |
| BART source imported | [Pinned installation](https://github.com/vixttha/Animated-Videos/blob/c271bf4692edfcea0c6979ee1f81d5521dca4b44/INSTALLATION-PIN.json) | No fresh rig or render trial |
| Provenistem source installed | [Official package pin](https://github.com/vixttha/Animated-Videos/blob/b27756aa25a11e6a7d5067adc0f173d7d9711911/INSTALLATION-PIN.json) | Source integrity is not feature implementation |
| A.R.C.H bootstrap completed | [Public runner receipt](https://github.com/vixttha/Animated-Videos/actions/runs/49478262844) | Bootstrap alone is not a live observation |
| README HQ candidate imported | [Source pin](https://github.com/vixttha/Animated-Videos/blob/cfbc1ed896ddb2d923b662b56f433f88df9b5efe/INSTALLATION-PIN.json) | Unpublished candidate; no official release claim |

Rendering is intended to use standard free GitHub-hosted public runners. Benchmark representative frames, then choose frame ranges and output settings. Do not claim throughput, visual quality or video readiness before evidence exists.

## Asset rights and public visibility

Use original or appropriately licensed assets, textures, sound and dependencies. Record source and attribution for each asset; keep secrets and confidential material out of public history. Making a repository private later does not recall previously obtained copies.

Upstream licenses remain applicable to the individual tools. No blanket license for new film assets is granted by this README.

## Contribute and continue

Report project-specific issues in [Animated Videos issues](https://github.com/vixttha/Animated-Videos/issues) and reproducible toolkit defects in [BART issues](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/issues). Include exact revisions and relevant non-confidential evidence. Major scope and publication decisions require owner approval.

**Next milestone:** Choose the first film concept and approve a bounded asset, rig and rendering feasibility trial. No specific character, duration or visual style is assumed.
