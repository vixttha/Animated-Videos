# G0 prerequisite closure — 2026-12-16

## Disposition

**Applicable G0 prerequisites for the bounded G1 software-pipeline test are closed.** This is not a claim that every future film-production prerequisite is resolved. AV-LAW-001 remains intentionally unresolved.

## Closed for G1

1. **Decision preservation:** 202 unique records; 201 approved and one unresolved. Category 1 Q2–Q15 exact question and answer text has been transcribed from the owner's original message in this conversation. Q1 remains unresolved.
2. **Repository baseline:** `Production-Pipeline` was created from `main` commit `9335fdf77d64a466bb684d3ecc84234562f41ade`. Main and the five pre-existing branches remain unchanged.
3. **Single-agent authority:** one agent executes producer, validation, and internal-auditor responsibilities in one sequential lane.
4. **G1 rights:** use only original test geometry and project scripts; no third-party art, textures, fonts, music, or external assets. The repository has no blanket creative-asset license; no new license is implied.
5. **G1 infrastructure:** standard free public GitHub-hosted runners are used only for genuine software development/testing of the pipeline in this repository. The workflow has bounded sequential jobs, read-only permissions, no secrets, no GPU, no schedule, no paid services, and no automatic retry. GitHub's terms restrict hosted-runner use to software-project production, testing, deployment, or publication and prohibit disproportionate use. This G1 fixture is pipeline testing, not a creative render farm.
6. **Toolchain candidates:** BART source snapshot, Blender archive, Python version, FFmpeg source version, and GitHub Actions are pinned in the G1 specification. Downloads are verified during execution; runtime and build receipts are recorded.
7. **Storage:** workflow artifacts are temporary review evidence with seven-day retention and a 50 MiB cap. Durable source scripts, manifests, and final acceptance receipts are committed to this branch after review. No large frame cache is committed.
8. **Failure handling:** stop on failed checks, mismatched fingerprints, rights/policy uncertainty, resource-budget breach, or unavailable visual evidence. No automatic retries or silent tolerance changes.

## Explicitly not closed / future blockers

- **AV-LAW-001:** unresolved by owner direction. It is not needed to run this narrow G1 fixture, but any architecture decision that depends on it remains blocked.
- **G2 creative rendering:** not authorized on GitHub Actions as a general-purpose creative render service. The owner’s current infrastructure law prohibits paid or alternative infrastructure. Therefore final Seedkeeper rendering cannot begin until a policy-compliant solution is established and authorized.
- **Film distribution rights:** no blanket license for original film assets, writing, models, textures, or audio is selected. No external assets or audio are used in G1. Public film distribution remains blocked until the owner selects the applicable rights terms.
- **Production-HQ and Asset-Library:** their responsibilities are approved, but their branches are not created by this authorization.
- **Seedkeeper production assets and rig:** not yet built. The current document is a proposed model-ready specification, not a 3D model or rig.

## Official policy and tool references

- GitHub Actions terms: https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features
- GitHub-hosted runner specifications: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job
- Blender LTS releases: https://www.blender.org/download/lts/
- Python 3.12.16 release: https://www.python.org/downloads/release/python-31216/
- FFmpeg 9.1 source and release verification: https://www.ffmpeg.org/download.html
- FFmpeg licensing: https://www.ffmpeg.org/legal.html


## Roadmap execution update — 2026-12-16

A later owner authorization directed execution of the seven-phase roadmap. Three branches have now been established from main baseline `9335fdf77d64a466bb684d3ecc84234562f41ade`:

- `Production-HQ` — film identities, creative specifications, production plans and histories.
- `Asset-Library` — reusable asset catalog, schema, provenance, validation and promotion policy. Its catalog is empty; no asset has been promoted.
- `film/AV-0001-the-seedkeeper` — independent AV-0001 preproduction workspace.

This update does not alter the historical scope of the original G0 closure. It does not close AV-LAW-001, authorize creative rendering, or claim that film assets or an animatic have been built.
