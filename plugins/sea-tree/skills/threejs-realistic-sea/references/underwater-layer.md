# The underwater layer

Everything here happens in the water plane's fragment shader. `P` is the surface point (`y = 0`),
`V` the direction to the camera, `nrm` the wave normal.

## Refract

`rd = refract(-V, nrm, 1.0/1.333)`. Clamp `rd.y` to at most about `-0.08` and renormalise, so a
ray can never run parallel to the surface and divide by zero later.

## Find the floor

Write the seabed as a height function `floorH(xz)` that is always negative.

- **Smooth floor:** fixed-point iteration converges in 3 to 4 steps:
  `t = mix(t, floorH(P.xz + rd.xz * t) / rd.y, 0.85)`.
- **Floor with bumps (rocks, corals):** fixed point diverges where a bump's slope is steep
  relative to the ray. First solve the smooth base floor, then march the last
  `maxBumpHeight / -rd.y` of the ray in about 6 steps and finish with one linear interpolation
  between the last two samples.

Skip the bump march beyond the distance where bumps are visible.

Get the floor normal from two extra height samples a few centimetres away.

## Things that stand in the water

For each axis-aligned box that continues below the surface, do a 2D slab test in `xz` and keep the
nearest entry distance that is in front of the floor hit. Give each box a top height: a box whose
top is at or above 0 reaches the surface (a pier); a negative top is a submerged step or footing,
and the ray can also hit its top face at `t = top / rd.y`.

Do not let a box that reaches the surface extend past its mesh in plan. The part not covered by
the mesh would be drawn as stone at water level. If you want a wider footing, give it a negative
top.

Islands and beaches: write their shape as a formula, use `max(base, island)` in `floorH`, and
build the mesh from the same formula in JS. Use only operations that behave the same in JS and
GLSL (sin, cos, exp), not hash noise, for the part that must match.

## Shade the hit

```glsl
float depth   = -hit.y;
vec2  xs      = hit.xz + sunRefr.xz * (depth / sunRefr.y);     // where this light entered the water
float shadow  = shadowAt(vec3(xs.x, 0.0, xs.y) - sunDir * 0.08);
float caustic = caustics(xs, depth);
vec3  light   = sun * NdotL * shadow * caustic * exp(-absorb * depth / sunRefr.y)
              + ambient * exp(-absorb * depth);
vec3  under   = albedo * light * exp(-absorb * t) + scatter * (1.0 - exp(-0.075 * t));
```

`sunRefr` is the sun direction refracted into the water, pointing up toward the light. Compute it
once in JS.

`absorb` near `(0.36, 0.062, 0.034)` per metre and `scatter` near `(0.008, 0.085, 0.20)` times the
light give Mediterranean water. Raise green absorption for colder, greener water.

## Caustics

```glsl
vec2 H   = waveHess(xs, px);                // x: trace, y: determinant
vec3 a   = min(depth, 5.0) * vec3(0.235, 0.25, 0.265);
vec3 det = 1.0 - a * H.x + a * a * H.y;
vec3 I   = min(1.18 / (abs(det) + 0.18), 4.5);
```

The three slightly different `a` values give a faint colour fringe on the bright lines. Fade the
effect with depth (`mix(1, I, exp(-depth * 0.12))`) and weaken it on vertical walls.

## Reading the shadow map by hand

Pass the texture of the light's shadow map and the light's shadow matrix (both on `light.shadow`) as uniforms each frame after the first
render. In the shader, transform the world point by the matrix, divide by w, reject points outside
`[0,1]`, and compare depths with a few taps.

- Push the lookup point about 8 cm away from the light before testing. The water plane does not
  cast shadows, so this cannot cause acne, and it lets thin objects resting on the surface (a leaf
  at 3 cm) register.
- **Version caveat.** In Three.js r160 the shadow map stores depth packed into RGBA; unpack it with
  `unpackRGBAToDepth` from the `packing` chunk. Newer releases may use a depth texture instead.
  Keep to that release; if you must use another one, check how its shadow map stores depth
  before copying the lookup.
- When the scene is rendered twice per frame (reflection and main), set
  `renderer.shadowMap.autoUpdate = false` and `needsUpdate = true` once per frame.

## Procedural floor content

Sand: two noise octaves for colour, a warped sine for ripples, a hashed grain that fades with
distance. Tiles and mosaics: quantise position to a tile grid, evaluate the pattern at the tile
centre so each tile is one colour, darken the grout by distance to the tile edge. Fade grout and
grain as the pixel footprint approaches the tile size.

## Fish

Draw fish in the same shader: intersect the refracted ray with a horizontal plane at the fish's
depth, transform into the fish's frame, evaluate a silhouette (body width profile along the
length, a travelling sine for the swimming motion, tail and fins), and blend over the floor if the
fish is nearer than the floor hit. Re-evaluate the silhouette at the sun-projected floor point for
its shadow.

For a school of many small fish, do not loop over them. Lay a grid in the school's own frame, put
one fish per cell with jitter small enough that it stays inside its cell, and test only the cell
the pixel falls in.
