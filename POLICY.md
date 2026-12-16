# Asset Library Policy

## 1. Identity

Every asset receives a permanent identity and independent semantic version. A revision does not create a new identity. A materially different design that cannot remain compatible becomes a new identity or an explicitly related variant.

## 2. Source preservation

- Preserve authoritative native editable files.
- Never overwrite the only accepted original during refinement.
- Keep derived exports, previews, caches and final delivery files distinct.
- Record SHA-256, branch, commit and source path for accepted revisions.

## 3. Provenance and rights

Record creation method, source, creator/rights holder, attribution, license, modification history and permitted reuse. Unknown rights block promotion. Do not infer permission from public availability.

## 4. Dependencies

Pin exact asset identities and versions. Distinguish required and optional dependencies. Validate compatibility before a dependent film adopts an asset. Never silently float a dependency to a newer version.

## 5. Validation

Technical and artistic validation are independent:
- Technical: geometry, transforms, topology, normals, intersections, scale, dependencies, rig/deformation readiness and file integrity as applicable.
- Artistic: silhouette, proportions, materials, readability, intended purpose and approved film art direction.
- Reproducibility: native source, settings, dependencies and creation steps can be inspected or repeated within declared tolerances.

A test may be not applicable only with a documented reason. Exceptions are not passes.

## 6. Lifecycle

- `draft`: incomplete record or source.
- `candidate`: source exists and is under review.
- `validated`: rights known, required technical and artistic gates pass, and evidence is preserved.
- `deprecated`: discouraged for new use but retained for compatibility.
- `superseded`: a newer accepted revision or successor exists.
- `retired`: no longer approved for new production use; historical records remain.

Never delete a referenced historical revision as a cleanup shortcut.

## 7. Promotion

Promotion from a film workspace requires a review record, demonstrated reuse value, rights evidence, compatibility checks, technical acceptance, artistic acceptance, preview evidence and reproducibility evidence. Film-specific assets may remain in their film branch if reuse value is not demonstrated.

## 8. Minimal infrastructure

The catalog is a version-controlled JSON file. No database, server, package, scheduler or external service is required. Search can use repository text and the catalog itself.
