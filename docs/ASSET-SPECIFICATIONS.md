# AV-0001 — Asset Specifications

**Status:** Complete preproduction specification. No asset files have been created or accepted yet.  
**Units:** metres.  
**Coordinate convention:** Z-up, right-handed scene, metric units, object origins at meaningful pivots or geometric centers as specified.

## 1. Asset register

| Identity | Asset | Required version | Status |
|---|---|---:|---|
| `AV-0001-CHAR-001` | Mechanical greenhouse caretaker | 1.0.0 | Specified; not built |
| `AV-0001-RIG-CHAR-001` | Caretaker rigid mechanical rig | 1.0.0 | Specified; not built |
| `AV-0001-ENV-PLANT-001` | Struggling seedling | 1.0.0 | Specified; not built |
| `AV-0001-PROP-POT-001` | Chipped terracotta pot | 1.0.0 | Specified; not built |
| `AV-0001-ENV-GREENHOUSE-001` | Compact greenhouse corner | 1.0.0 | Specified; not built |
| `AV-0001-MAT-001` | Sage/ivory enamel and joint materials | 1.0.0 | Specified; not built |
| `AV-0001-LGT-001` | Ambient and maintenance-lamp setup | 1.0.0 | Specified; not built |
| `AV-0001-CAM-001` | Master camera | 1.0.0 | Specified; not built |
| `AV-0001-ANIM-001` | Discovery-to-illumination performance | 1.0.0 | Specified; not built |

IDs are permanent identities. Revisions change the version, not the identity. Do not register a speculative file as a validated library asset.

## 2. Caretaker — AV-0001-CHAR-001

### Overall envelope

- Height: 0.55 m from floor to antenna tip.
- Maximum body width excluding lamp arm: 0.28 m.
- Body depth: approximately 0.22 m.
- Ground origin: centered between the feet at floor level.
- Silhouette: compact, grounded, softly rounded, slightly asymmetrical due to the lamp arm.

### Components

| Component | Target dimensions / intent | Construction |
|---|---|---|
| Base chassis | 0.20 W × 0.15 D × 0.08 H | Rounded compact lower housing |
| Feet | each 0.10 W × 0.15 D × 0.045 H | Broad, flat, dark underside; fixed to floor |
| Torso | 0.19 W × 0.14 D × 0.22 H | Rounded industrial enclosure |
| Head shell | 0.18 W × 0.15 D × 0.14 H | Rounded rectangular shell, modest bevels |
| Status apertures | two narrow 0.035 × 0.008 elements | Mint emissive, no mouth |
| Antenna | 0.04 m exposed height | Short restrained antenna |
| Upper lamp link | 0.11 m pivot-to-pivot | Rigid metal link |
| Forearm link | 0.12 m pivot-to-pivot | Rigid metal link |
| Lamp housing | approximately 0.075 m diameter | Compact directional lamp head |
| Joint covers | sized to pivots | Dark metal, readable mechanical connection |

The target dimensions are modeling guides. Maintain the overall envelope and stable proportions; adjust internal component dimensions to achieve believable pivots and clearances.

### Design restrictions

No human face, mouth, fingers, clothing, walking legs, exposed wires as decoration, random bolts or dense greebles. Use only visible fasteners and panel seams that improve scale and construction.

## 3. Rig — AV-0001-RIG-CHAR-001

Rigid hierarchy candidate:

```text
ROOT (fixed to floor)
└── TORSO (optional 0–3° settle only)
    ├── HEAD_YAW
    │   └── HEAD_PITCH
    └── LAMP_SHOULDER
        └── LAMP_ELBOW
            └── LAMP_PITCH
                └── LAMP_HOUSING
```

- Root and feet remain fixed.
- Head yaw target: 0–14° toward the plant.
- Head pitch target: 0–6° downward.
- Shoulder movement: set from modeled pivot geometry; target approximately 25–40°.
- Elbow movement: target approximately 35–55°.
- Lamp pitch: target approximately 10–25° toward the plant.
- No organic deformation, skinning, facial rig, IK switching, physics or secondary simulation is required.
- Set origins at actual mechanical pivots before parenting.
- Confirm collision clearance through full motion, not only at key poses.

## 4. Seedling — AV-0001-ENV-PLANT-001

- Overall height above pot rim: approximately 0.22–0.26 m.
- Three to five broad, readable leaves with visibly drooping tips.
- One restrained central shoot; no flower or dramatic bloom.
- Leaves are individually identifiable and shaped to catch the lamp light.
- Use a simple stem and leaf geometry; avoid thin geometry that disappears at 640×360 preview scale.
- No growth animation. The plant's condition is communicated by its initial pose and the light reveal.

## 5. Pot — AV-0001-PROP-POT-001

- Height: approximately 0.18–0.20 m.
- Top outside diameter: approximately 0.16 m.
- Base diameter: approximately 0.11 m.
- Rim thickness: approximately 0.012 m.
- Slight taper, believable wall thickness, one or two restrained chips.
- Matte terracotta with subtle roughness and low-contrast surface variation.
- No logo, lettering or external texture source.

## 6. Greenhouse — AV-0001-ENV-GREENHOUSE-001

Build only the camera-visible corner:
- floor footprint approximately 2.8 m wide × 2.2 m deep;
- visible wall/roof structure approximately 1.8 m high;
- a small number of dark metal ribs;
- simple glass panels with restrained reflections;
- aged concrete or stone floor;
- at most two background pots, kept out of the primary silhouette;
- no distant greenhouse extension, exterior landscape, weather simulation, volumetric fog or particle system.

The environment must frame the caretaker and seedling rather than compete with them.

## 7. Materials and lighting

Create original materials only. Use the palette in `CREATIVE-SPEC.md`. Keep enamel satin, joints slightly rougher, pot matte and leaves matte with restrained subsurface response if the chosen renderer supports it. Use cool ambient fill and one warm motivated lamp source. Emission and illumination must be controlled separately where required so the lamp lens does not become a featureless white patch.

## 8. Dependencies and promotion

The character rig depends on the character model's pivot layout. The scene depends on the character, plant, pot, environment, materials, lighting and camera. The animation depends on the accepted rig. Version each independently. No asset is promoted to Asset-Library until its native source, rights, technical validation, artistic review, compatibility and reproducibility are evidenced.
