# Animated Videos — Asset Library

**Branch:** `Asset-Library`  
**Purpose:** One searchable, versioned catalog of reusable assets that have passed the required technical, artistic, rights and reproducibility checks.

## Current state

- The catalog is initialized and intentionally empty.
- No Seedkeeper model, rig, material, environment, animation or other asset has been promoted.
- AV-0001 specifications are in [the Seedkeeper film workspace](https://github.com/vixttha/Animated-Videos/tree/film/AV-0001-the-seedkeeper).
- G1 evidence is not a creative asset and is not an Asset-Library entry.

## Structure

- `catalog/ASSET-CATALOG.json`: authoritative index; one record per accepted asset identity/version.
- `schemas/ASSET-RECORD.schema.json`: record contract.
- `templates/ASSET-RECORD.template.json`: starting point for a candidate record.
- `POLICY.md`: identity, version, validation, promotion and lifecycle rules.
- `RIGHTS-AND-LICENSING.md`: rights and license boundary.

## Asset record requirements

Each asset has a permanent identity, readable name, category, independent semantic version, native editable source, source hash, provenance, rights evidence, pinned dependencies, technical validation, artistic validation, compatibility, preview references and lifecycle state.

## Promotion rule

An asset enters the catalog as `validated` only after:
1. its native source and exact revision are preserved;
2. provenance and permitted reuse are established;
3. all required dependencies are pinned and compatible;
4. technical validation passes;
5. artistic validation passes against an approved film or reusable style requirement;
6. reproducibility and preview evidence are retained;
7. a reviewed promotion record is committed.

A passing technical test alone is not artistic acceptance. Unknown rights block promotion.

## Tool boundary

BART is used only for verified asset-engineering operations. Blender handles modeling, materials, rigs, animation and scene work outside BART's verified scope. The library does not require a database, server, scheduler, plugin or external runtime dependency.

## License and ownership

This branch does not grant a license to original characters, models, scenes, textures, animation or other creative assets. The PolyForm Strict license on `Production-Pipeline` applies only to the pipeline software paths specified in that branch's license. Third-party materials retain their own terms and may not be added without verified rights.
