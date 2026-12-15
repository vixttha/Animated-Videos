# Animated Videos

An independent production workspace for creating original animated videos with [BART (Blender-Agent Refinement Toolkit)](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit) and Blender.

**Status:** Production foundation. No completed film, production-ready rig or validated rendering pipeline has been published yet.

## What we make

- Original 3D characters, creatures, props and environments.
- Refined meshes, materials, rigs and reusable animation clips.
- Storyboards, scenes, lighting, camera work and rendered videos.

BART provides bounded asset creation, inspection, conversion and mesh repair. Rigging, animation and rendering beyond its current interface will use reviewed Blender production scripts. Findings about BART belong in its upstream issue tracker; this repository is not BART's product source.

## Repository directory

The production workspace and its independent tool branches serve different purposes. They are not merged into each other.

| Branch | Responsibility |
| --- | --- |
| [main](https://github.com/vixttha/Animated-Videos/tree/main) | Project identity and approved production entry point |
| [BART](https://github.com/vixttha/Animated-Videos/tree/BART) | Pinned BART source snapshot for asset production |
| [Provenistem](https://github.com/vixttha/Animated-Videos/tree/Provenistem) | Blank ideas and features library for this project |
| [README-HQ](https://github.com/vixttha/Animated-Videos/tree/README-HQ) | Pinned README HQ review candidate for documentation |
| [A.R.C.H](https://github.com/vixttha/Animated-Videos/tree/A.R.C.H) | Repository branch library and workspace coordination; verified bootstrap, first observation pending |

See [all branches](https://github.com/vixttha/Animated-Videos/branches) for the actual repository inventory. Each tool retains its upstream identity, license and independent versioning.

## Production workflow

Concept and storyboard → asset creation → mesh refinement → rigging → animation → scene and camera setup → frame rendering → video assembly → visual and technical validation.

Start with the BART branch's README and installation pin to inspect its capabilities and prerequisites. Review the intended film concept before starting a production branch. Preserve source assets, use reviewed scripts, and validate model deformation, animation and rendered frames before accepting a video.

Use one scoped agent lane for each authorized task. Rendering and verification are intended to use free standard GitHub-hosted public runners only; no rendering workflow or completed run is claimed here.

## Asset rights and visibility

Use original or appropriately licensed assets, textures, audio and dependencies. Keep attribution and provenance with each production. This public repository must not contain confidential material. Making it private later does not revoke previously obtained copies. Upstream tool licenses remain applicable; no blanket license for new film assets is granted here.

## Tool sources

[BART](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit) · [Provenistem](https://github.com/vixttha/Provenistem) · [A.R.C.H](https://github.com/vixttha/A.R.C.H-Active-Retired-Continuous-History) · [README HQ](https://github.com/vixttha/README-HQ)
