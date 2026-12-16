# AV-0001 — Animation Breakdown

**Frame rate:** 24 FPS. **Frame range:** 1–144 inclusive. **Duration:** 6 seconds.  
**Method:** authored keyframes on a simple rigid hierarchy. No simulation or procedural motion.

| Frame | Time | Head | Lamp arm | Light | Body / root |
|---:|---:|---|---|---|---|
| 1 | 0.00 s | Neutral, looking slightly down | Resting, aimed low | Off / low idle | Root fixed; feet planted |
| 24 | 0.96 s | Neutral | Resting | Low idle | Still |
| 36 | 1.46 s | Yaw toward plant, up to 10° | Resting | Low idle | Optional 1° attention lean |
| 48 | 1.96 s | Holds gaze | Resting | Low idle | Pause |
| 72 | 2.96 s | Holds gaze | Shoulder and elbow reach the first aim pose | Begin gradual warm ramp | Root fixed |
| 84 | 3.46 s | Holds gaze | Fine lamp pitch correction | Warm pool reaches pot and lower leaves | No foot motion |
| 96 | 3.96 s | Holds gaze | Final aim pose | Target illumination reached | Stable |
| 120 | 4.96 s | Soft return toward neutral, not away from plant | Settles into comfortable hold | Stable warm output | Optional 0–2° torso settle |
| 144 | 5.96 s | Holds | Holds | Stable | Final pose held |

## Interpolation and motion

- Use eased interpolation for head and lamp movement; avoid mechanical snapping.
- Use a deliberate pause between discovery and lamp movement.
- Lamp intensity ramps smoothly over frames 73–96.
- Avoid keyframe overshoot that causes joint-limit violations.
- The lamp must not intersect the head, torso, plant or pot.
- The lamp target direction should be validated at frames 72, 84, 96 and 120.
- Root, base and feet remain fixed for the entire shot.
- No plant growth, leaf simulation, camera shake, secondary motion, facial animation or physics.

## Required animation checks

1. Inspect frames 1, 36, 48, 72, 84, 96, 120 and 144.
2. Play all 144 frames at intended frame rate.
3. Verify continuous movement, no popping, no joint inversion, no intersection and no foot sliding.
4. Verify lamp direction and the warm light pool.
5. Record any intentional mechanical overlap as an explicit exception; otherwise treat intersections as defects.
