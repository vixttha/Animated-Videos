# The Seedkeeper — model-ready asset and rig specification candidate

> Historical initial planning draft retained for traceability. The canonical completed AV-0001 asset specification is now `film/AV-0001-the-seedkeeper/docs/ASSET-SPECIFICATIONS.md`; use that branch for current production direction.


**Status:** Planning specification only. Dimensions and component decisions below are proposed modeling targets, not yet owner-approved final art or built assets.

## Permanent identity and records

- Film: `AV-0001` (proposed).
- Hero character: `AV-0001-CHAR-001` — mechanical greenhouse caretaker.
- Plant: `AV-0001-ENV-PLANT-001` — struggling seedling.
- Pot: `AV-0001-PROP-POT-001` — chipped terracotta pot.
- Environment: `AV-0001-ENV-GREENHOUSE-001` — small greenhouse corner.
- Rig: `AV-0001-RIG-CHAR-001` — rigid mechanical hierarchy; independent version identity.

Each asset record must retain a permanent ID, readable name, category, version, native source path, dimensions/units, dependencies, creation method, provenance/rights, accepted variants, preview, validation evidence, and lifecycle status.

## Character dimensions and components

Proposed overall height: 0.55 m. Use metric units and a consistent local origin at the center of the ground/root. Keep feet planted on the floor.

| Component | Proposed identity | Construction / intent |
|---|---|---|
| Base and feet | `CHAR-001-BASE` | Compact lower chassis, two broad feet, no walking animation |
| Torso | `CHAR-001-TORSO` | Rounded industrial housing; slight lean only if needed |
| Head shell | `CHAR-001-HEAD` | Rounded rectangular housing with restrained bevels |
| Eye apertures | `CHAR-001-EYES` | Two narrow emissive mint elements; independent brightness optional |
| Antenna | `CHAR-001-ANTENNA` | Small simple detail, no secondary simulation |
| Lamp upper arm | `CHAR-001-LAMP-UPPER` | Rigid link from shoulder to elbow |
| Lamp forearm | `CHAR-001-LAMP-FOREARM` | Rigid link from elbow to lamp housing |
| Lamp housing | `CHAR-001-LAMP-HEAD` | Directional maintenance light, warm emissive detail |
| Joints | `CHAR-001-JOINTS` | Dark metal pivot covers and visible mechanical connection |

Use a limited set of repeatable fasteners and panel seams. Preserve clean silhouette and readable joint axes. Avoid detail that will not be visible in the chosen shot.

## Rig hierarchy candidate

```text
ROOT (fixed to floor)
└── TORSO (small optional lean)
    ├── HEAD_YAW
    │   └── HEAD_PITCH
    └── LAMP_SHOULDER
        └── LAMP_ELBOW
            └── LAMP_PITCH
                └── LAMP_HOUSING
```

Use rigid part parenting or an armature with rigid bone weights. No organic skin deformation is required. Set origins at physical pivots before parenting. Define joint axes and limits from actual mechanical geometry; proposed movement ranges must be confirmed in the model. Head movement is small and deliberate. Lamp shoulder/elbow/pitch provide the only required expressive reach. The root and feet remain fixed. No full-body walk cycle.

## Animation requirements

At 24 FPS, initial six-second animatic is frames 1–144. The key action is head attention, short pause, lamp-arm movement, light ramp, and final hold. Use authored keyframes and linear or eased interpolation selected during visual review. Avoid autonomous procedural motion and physics for this first film. Validate joint clearance, lamp target direction, no accidental intersections, no foot sliding, no abrupt exposure change, and no flicker.

## Plant and pot

Proposed pot height 0.22 m, unbranded chipped terracotta. Seedling has approximately 3–5 sculpted drooping leaves with a clear silhouette. Do not animate rapid growth. The emotional change comes from illumination and the caretaker's action, not a biological time jump.

## Greenhouse corner

One compact set with a few metal ribs, glass panels, aged concrete floor, and a small number of background pots. Keep detail concentrated in the camera-visible region. Suggest condensation through restrained material detail; no heavy fog or particles. Use only original geometry and materials for the first film.

## BART / Blender responsibility

BART may create suitable base primitives and inspect/convert/repair supported mesh candidates. Preserve originals and create outputs separately. BART's reports do not certify topology, rig readiness, materials, or artistic suitability. Blender is responsible for custom geometry, pivots, rigid rig hierarchy, materials, lighting, scene assembly, animation, and final validation.

## Validation before promotion

Validate metric dimensions, transforms, object origins, mesh topology, normals, intersections, part identities, material readability, rig hierarchy, joint ranges, animation continuity, planted feet, lamp direction, and preview playback. Promote to Asset-Library only after accepted reuse value, provenance/rights, compatibility, and reproducibility are demonstrated and promotion is separately authorized.
