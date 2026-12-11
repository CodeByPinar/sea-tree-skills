---
name: threejs-realistic-sea
description: Builds realistic, real-time sea, lake, pool or lagoon water in Three.js on a single flat plane, with a clear see-through bottom, refraction shimmer, caustics, depth colour, live reflections, sun glitter and floating objects that ride the waves. Use this skill whenever the user wants water, sea, ocean, a pond, a pool, a lagoon, a harbour or a shoreline in a Three.js or WebGL scene, asks to make existing water "more realistic", or complains that water looks flat, like plastic, like a mirror, like a swimming pool or like jelly, even if they never mention shaders.
license: MIT
---

# Realistic sea on a flat plane (Three.js)

Convincing water does not need a displaced mesh or a simulation. One flat plane and one fragment
shader are enough, because what the eye reads as "water" is two images blended by viewing angle:

1. **The underwater layer** is what you see looking down: the bottom, bent by the waves, tinted by
   depth, with light patterns dancing on it.
2. **The surface layer** is what you see looking across: a mirror of the sky and of everything
   standing above the water, plus the sun's glitter.

Fresnel reflectance blends them. Steep view: mostly layer 1. Grazing view: mostly layer 2. Get both
layers and the blend right and a flat plane reads as deep, wet, moving water.

Start from the starter page. `references/starter-page.md` holds its complete source as one code
block: a single working HTML file of about 330 lines with every piece below wired together. Save
that block as an `.html` file, unchanged, and grow it; do not start from an empty file, because the
pieces depend on each other in ways that are easy to get subtly wrong. Copy the block out with a
tool rather than retyping it.

The page imports `three` and `three/addons/` as bare module names, so it needs an import map (or
the project's bundler) that resolves both to Three.js release 0.160. A comment in its `<head>` marks
where the import map goes.

## When this approach fits, and when it does not

It fits calm to moderate water seen from above the surface: coves, lagoons, pools, harbours,
lakes, a sea viewed from a terrace or a boat. It is at its best when the bottom should be visible.

It does not fit storm seas, breaking surf, or a camera that goes under water or skims the crests.
Those need real displacement (Gerstner or FFT). Say so rather than stretching this method.

## The rules that make it work

### 1. One wave table, read by both the shader and JavaScript

Define waves once as a list of `(direction, wavenumber, amplitude, angular speed, phase)` and feed
the same numbers to the shader (as uniform arrays) and to a JS function. The shader uses them for
the normal; JS uses them to bob and tilt floating objects. If the two drift apart, boats visibly
slide against the waves, and that one mismatch breaks the illusion more than any missing effect.

Use roughly 4 long swells (2 to 30 m) and 6 to 10 short ripples (0.1 to 1.3 m), spread over many
directions. Give each a slope (`amplitude * wavenumber`) of about 0.03 to 0.05. The short ones are
what make caustics and glitter; without them the water looks like slow jelly.

A pure sum of sines repeats and looks synthetic. For the short waves only (the ones JS never
needs), add a slow noise offset to the phase and multiply the amplitude by a slow noise "gust"
field. See `references/waves.md`.

### 2. Fade what a pixel cannot resolve, and keep what you faded as roughness

Compute the world-space footprint of a pixel (`px`, from `dFdx/dFdy` of the world position). Fade
out each wave as its wavelength approaches the pixel size. This removes shimmer aliasing.

Do not throw the faded energy away. Sum the slope variance you removed (`lostVar`) and use it as
roughness: it lowers and reshapes Fresnel, blurs the reflection, and widens the sun glint. This is
what makes far water dark and textured instead of a perfect mirror of the horizon, which is the
single most common tell of fake water.

### 3. The underwater layer is analytic, not rendered

Refract the view ray at the wave normal, then intersect it with the scene's underwater world as
*mathematics*: a seabed height function, plus axis-aligned boxes for anything that continues below
the surface (quay walls, piers, steps). Shade the hit point procedurally.

Why not render the underwater scene to a texture and distort it? Because true ray intersection
gives real parallax and exact refraction with no screen-space smearing at object edges, and it
costs one shader instead of a third scene pass.

Consequences you must respect:

- The water plane is opaque. Anything below `y = 0` that is a mesh is simply hidden. So every
  object that enters the water needs an analytic twin below the surface, and the two must meet
  exactly at the waterline.
- Keep one source of truth. Define boxes and islands as data, build the meshes from that data, and
  pass the same data as uniforms.
- If you add detail to a mesh that the formula does not have (crags on an island), fade that
  detail to zero at `y = 0` so the mesh still meets the analytic floor.

Details, including the heightfield march and the box test: `references/underwater-layer.md`.

### 4. Depth colour comes from absorption, not from a gradient

Attenuate light per channel along its whole path (down from the surface, then back up to the eye):
`exp(-absorb * distance)` with `absorb` around `(0.36, 0.062, 0.034)` per metre. Red dies first, so
shallow sand stays pale, two metres is turquoise, ten metres is blue. Add a small in-scatter term
for the deep colour. Painting a blue gradient by depth instead looks like a swimming pool.

### 5. Caustics come from the same waves

Light focuses where the wave surface curves. For a height field `h`, brightness on the floor is
about `1 / |det(I - a * Hessian(h))|` with `a` proportional to depth. The Hessian of a sum of sines
is analytic, so this costs one extra loop and is automatically in sync with the surface. A
scrolling caustic texture is never in sync, and people notice.

### 6. Read the real shadow map for the seabed

Bridges, boats and lily pads must cast shadows on the bottom; it is one of the strongest depth
cues. Sample the directional light's shadow map by hand in the water shader, at the point where
the light *entered* the water, not at the floor point. See `references/underwater-layer.md` for
the lookup and the Three.js version caveat.

### 7. The surface layer is a planar reflection plus a physical glint

Render the scene from a camera mirrored through the water plane into a half-resolution target,
with a clip plane at the surface. Sample it with the mirror camera's own projection, offset by the
wave normal. Give the target mipmaps and bias the lookup by roughness.

For the sun, do not use `pow(dot(R, L), n)`. Use the slope distribution: a Gaussian of the
difference between the slope needed to mirror the sun into the eye and the slope the wave actually
has, with variance `lostVar`. It produces a correct long sun road that narrows toward the horizon
and sparkles on individual facets up close. Clamp it; an unclamped glint feeds bloom and washes
the whole frame white. See `references/surface-layer.md`.

### 8. Floating objects

Give each object the JS wave sum, limited to waves longer than the object (a boat ignores ripples).
Set height from the wave height and tilt from the slope. Because the plane is flat and opaque:

- Flat things (leaves) must stay slightly above `y = 0` or they vanish; scale their bobbing down.
- Open hulls would show water inside. Draw a depth-only lid over the opening (`colorWrite: false`)
  with a render order between the hull and the water, and give the water the highest order. The
  interior can then sit below the waterline like a real boat.

## Build order

Work in this order and look at the result after each step. Each step is visible on its own, which
makes mistakes cheap to find.

1. Sky, sun direction, a few solid objects with shadows. No water yet.
2. Flat plane with the wave normal only, shaded as a mirror of a constant sky colour.
3. Underwater layer: floor function, absorption. Add a debug uniform that shows this layer alone.
4. Caustics, then the shadow-map lookup.
5. Planar reflection pass. Add a debug mode that shows the surface layer alone.
6. Roughness from `lostVar`: Fresnel, reflection blur, sky fallback for far water.
7. Sun glint.
8. Floating objects on the JS wave sum.
9. Only then: foam at edges, fish, ripples from clicks, time of day.

## Check your work by looking

Water bugs are visual and most do not throw errors. Render and inspect three views:

- **Straight down, underwater layer only.** The bottom should be sharp, refraction should wobble
  it gently, shadows of objects should fall where the sun says they should.
- **Low and grazing, surface layer only.** Objects should have upright mirror images that meet
  them at the waterline, and the sun should make a road.
- **Wide overview.** Shallow water pale, deep water dark blue, far water darker than the sky and
  not a mirror.

If a browser tool is available, take these screenshots yourself before reporting the work as done.
A hidden or background tab does not run `requestAnimationFrame`, so expose a `tick(dt)` function
(the starter does) and call it a few times before capturing.

## Known traps

Read `references/pitfalls.md` before debugging anything that looks wrong; nearly every strange
symptom in this technique is on that list with its cause.

## Reference files

- `references/waves.md`: wave table design, phase warp and gusts, ring ripples, JS parity.
- `references/underwater-layer.md`: floor march, boxes, absorption, caustics, shadow lookup, fish.
- `references/surface-layer.md`: mirror camera, roughness, Fresnel, sun glint, foam, far field.
- `references/pitfalls.md`: symptoms, causes and fixes.
- `references/starter-page.md`: the working starting point, as one code block to save as a file.
