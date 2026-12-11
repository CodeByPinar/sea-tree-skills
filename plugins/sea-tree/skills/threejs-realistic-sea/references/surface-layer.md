# The surface layer

## Planar reflection

Each frame, before the main render:

1. Build a mirror camera: position with `y` negated; forward and up vectors taken from the main
   camera and `y` negated; `lookAt(position + forward)`; copy the projection matrix.
2. Hide the water, set `renderer.clippingPlanes` to a plane just below the surface
   (`Plane(normal (0,1,0), constant 0.02)`), render the scene with the mirror camera into a
   half-resolution render target, then restore.
3. Store `bias * mirror.projectionMatrix * mirror.matrixWorldInverse` as a uniform.

In the shader, `ruv = (uReflMatrix * vec4(P, 1)).xy / w`. Because you project with the mirror
camera's own matrices, the handedness flip takes care of itself; do not also flip the texture.

Distort by the wave normal expressed in view space, more vertically than horizontally (reflections
stretch toward the viewer): `ruv += vec2(nv.x * 0.045, nv.z * 0.10)`. Clamp the result inside the
texture.

Custom `ShaderMaterial`s are not clipped by the global plane unless they opt in. For your own
shaders that draw geometry below the surface, discard there during the reflection pass.

Use a half-float target so the bright sky survives, enable mipmaps on it, and add an LOD bias from
roughness: `texture2D(uReflTex, ruv, clamp((sig - 0.02) * 40.0, 0.0, 4.0))`.

## Roughness and Fresnel

`sig2 = lostVar + 0.0004`, `sig = sqrt(sig2)`.

```glsl
float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0 * exp(-2.69 * sig)) / (1.0 + 22.7 * pow(sig, 1.5));
```

This is Schlick Fresnel averaged over a rough surface. Without it, grazing water tends to 100%
reflection and the far sea becomes a mirror of the horizon.

Rough far water also reflects sky from higher up, not from the horizon. Tilt the normal toward the
viewer by about `1.3 * sig`, reflect, and blend the reflection toward an analytic sky colour for
that direction as `sig` grows (`smoothstep(0.035, 0.10, sig)`). The result is the dark, saturated
band of open sea under a paler sky.

## Sun glint

```glsl
vec3  Hh   = normalize(V + sunDir);                 // half vector
vec2  dS   = -Hh.xz / Hh.y - waveSlope;             // slope needed minus slope present
float sg2  = sig2 + 0.0006;
float D    = exp(-dot(dS, dS) / (2.0 * sg2)) / (6.2832 * sg2);
float Fh   = 0.02 + 0.98 * pow(1.0 - dot(V, Hh), 5.0);
vec3  spec = sunColor * min(0.8 * Fh * D / (4.0 * max(V.y, 0.08) * pow(Hh.y, 4.0)), 12.0);
```

Close up, `sg2` is tiny and only facets that line up exactly light up: sparkle. Far away, `sg2` is
large and the glint spreads into a road. Multiply by the surface shadow so it does not shine
inside a bridge's shadow.

For "gold dust" in the unresolved zone, modulate `spec` by a cell pattern: hash-placed dots that
twinkle in time, with the cell size doubling per octave of distance and a blend between two
levels so nothing pops.

Keep the clamp. With bloom in the pipeline, set the bloom threshold above the brightness of
sunlit white walls so only the glint and the sun disc bloom.

## Blend and finish

```glsl
vec3 col = mix(under, refl, fres) + spec;
```

Then foam, then distance haze toward the horizon colour using the same formula as the scene fog so
islands and water fade together.

## Foam

Foam belongs where water meets something. Use what you already have: the analytic floor depth at
the surface point (shoreline), the 2D signed distance to each box that reaches the surface (quay
edges and piers), and the distance to a waterfall's impact line. Break each band up with animated
noise. Light foam with sun times surface shadow plus ambient.

## Debug switch

Keep a uniform that shows `under` alone or `refl * fres + spec` alone. Almost every water bug is
obvious in one of those two views and invisible in the blend.
