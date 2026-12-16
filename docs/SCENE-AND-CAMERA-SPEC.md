# AV-0001 — Scene, Camera and Lighting Specification

## Output and timeline

- Aspect ratio: 16:9.
- Target delivery: 1920×1080, subject to benchmark and separate rendering authorization.
- Preview: 640×360.
- Frame rate: 24 FPS.
- Start/end: frames 1–144.
- Color: standard display-referred video output; record the actual Blender view transform, look, exposure and output color settings in the scene manifest.
- Do not claim a render engine or final sampling configuration until tested on an authorized rendering route.

## Camera

- One camera, one continuous shot.
- Starting lens: 45 mm.
- Low three-quarter view, approximately 0.32–0.40 m above floor.
- Framing: caretaker on left, plant and pot on right; both fully readable.
- Keep the lamp head and seedling inside frame throughout movement.
- Use a moderate focus distance that keeps the caretaker's head and plant acceptably sharp.
- Depth of field is off for the first animatic; introduce subtle depth of field only if a full-resolution preview shows a clear benefit.
- No camera movement in the first pass. A 5% dolly-in is deferred unless it materially improves the final emotional beat.

## Environment

A small greenhouse corner, not a complete greenhouse. Use a simple floor, two visible structural planes, a few metal ribs and restrained glass. The background must not compete with the caretaker or plant. Keep all visible details original and reproducible.

## Lighting

- Cool, soft ambient fill establishes the dim greenhouse.
- One warm maintenance-lamp light motivates the reveal.
- Preserve detail in the sage shell, terracotta and leaf surfaces.
- Avoid clipped lamp highlights, broad bloom, heavy volumetrics, noisy fog or unexplained lighting changes.
- Use a simple, deterministic light setup. Record light type, intensity, colour, position, angle and shadow settings in the scene manifest.
- Any color-management choice must be recorded exactly rather than relying on machine defaults.

## Preview order

1. Flat-material camera blockout.
2. Silhouette and composition stills.
3. Full six-second low-resolution animatic.
4. Material and lighting preview stills.
5. Representative difficult-frame benchmark on the authorized route.
6. Only then determine final render settings.
