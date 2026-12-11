# Symptoms, causes, fixes

| You see | Cause | Fix |
|---|---|---|
| Far sea is a perfect mirror of the horizon, pale as the sky | No roughness from unresolved waves | Carry `lostVar` into Fresnel, reflection blur and the sky fallback |
| Shimmering noise in the distance | Waves smaller than a pixel still evaluated | Fade each wave by `px * k` |
| Whole frame washed white near the sun | Unclamped glint feeding bloom | Clamp the glint, raise the bloom threshold, lower bloom strength |
| Water looks like slow jelly | Only long waves | Add short ripples in many directions |
| Regular quilted pattern on the surface and in caustics | Plain sum of sines | Phase warp and gust modulation on the short waves |
| Boats slide against the waves | JS wave sum differs from the shader's | One table, same constants, change both in the same edit |
| Leaves or flat objects blink out | They dip below `y = 0`; the plane is opaque | Raise the base height, scale their bobbing down |
| Water visible inside an open boat | Plane drawn through the hull | Depth-only lid over the opening, render order hull < lid < water |
| A pier seems to stop at the waterline | No analytic twin below the surface | Add its box to the shader's list, built from the same data as the mesh |
| White foam or stone drawn on open water beside a pier | Analytic box wider than its mesh and reaching the surface | Match footprints, or give the extra part a negative top |
| Gap or step where an island meets the water | Mesh detail not present in the formula | Fade mesh-only detail to zero at `y = 0` |
| Shader works on one GPU, garbage on another | `smoothstep(a, b, x)` with `a > b` is undefined | Always write `1.0 - smoothstep(lo, hi, x)` |
| Shadows on the seabed are missing or everywhere | Shadow map format differs from the lookup | Pin the Three.js version; r160 packs depth in RGBA |
| Shadows of thin floating things missing | Lookup bias larger than the object's height | Push the lookup point away from the light instead of using a large bias |
| Shadow pass runs twice per frame | Two scene renders with auto update | `shadowMap.autoUpdate = false`, set `needsUpdate` once per frame |
| Bottom pattern jitters near the camera | Two giant triangles: interpolated position loses precision | Subdivide the plane (about 100 m cells) |
| Mirrored objects appear above their reflections, or upside-down ghosts | Underwater geometry not clipped in the reflection pass | Global clip plane, and discard in custom shaders |
| Painted interior of a boat reads as water | Pale blue paint with wavy seams | Use a warm interior colour |
| Blank screenshots when testing in a background tab | `requestAnimationFrame` paused | Expose `tick(dt)` and call it before capturing |
| Reserved-word compile error | Variables named `patch`, `sample`, `smooth`, `filter`, `input`, `output` | Rename; these are reserved in GLSL ES 3.0 |

## Things that are right but look wrong at first

- Reflections are weak when looking steeply down. That is Fresnel; lower the camera before
  concluding the reflection pass is broken.
- Red and terracotta on the bottom turn grey with depth. That is absorption.
- At sunset everything white turns orange, including foam and waterfalls. That is the light
  colour, not a bug.
