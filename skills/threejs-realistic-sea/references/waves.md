# Waves

## The table

Each wave is a travelling sine: `h = A * sin(k * dot(dir, p) - omega * t + phase)`.

| Field | How to choose it |
|---|---|
| wavelength | Swells 2 to 30 m, ripples 0.1 to 1.3 m. Use ratios that are not simple fractions of each other. |
| amplitude | Pick it from the slope you want: `A = slope / k`, slope 0.03 to 0.05 per wave. |
| direction | Swells within about 60 degrees of the wind. Ripples in all directions; crossing ripples make the caustic net. |
| omega | Deep-water dispersion `sqrt(9.81 * k)`. Multiply ripples by about 0.75 if they look frantic. |
| phase | Any fixed spread, for example `i * 1.7`. |

Pass them as `uniform vec4 uWave[N]` (dir.x, dir.z, k, amplitude) and `uniform vec2 uWaveP[N]`
(omega, phase). Keep `N` under about 20; the loop runs two or three times per pixel.

## What the shader computes from it

- **Height and slope** in one loop. The normal is `normalize(vec3(-hx, 1, -hz))`.
- **Hessian** (`hxx`, `hzz`, `hxz`) in a second loop, for caustics. Each term is
  `-A * k^2 * sin(phase)` times the direction products.
- **Fade and lost variance.** For each wave: `fade = 1 - smoothstep(0.8, 2.6, px * k)`. Multiply the
  amplitude by `fade`, and accumulate `0.5 * (A*k)^2 * (1 - fade^2)` into `lostVar`.

## Breaking the regular look

A plain sum of sines shows a quilted, repeating pattern. Two cheap fixes, applied only to waves
that JavaScript does not need (the short ones):

- **Phase warp.** Add `dot(warpDir_i, W(p))` to the phase, where `W` is a 2-component slow value
  noise scaled to a few radians. Crests stop being straight lines.
- **Gusts.** Multiply the amplitude by a slow noise field in roughly 0.35 to 1.6. This gives
  ruffled patches and glassy slicks, and because it also scales `lostVar`, the far sea gets wind
  streaks for free.

Compute both once per pixel and pass them into the wave loops. Ignore their gradients; they vary
slowly enough.

Give each wave two flags in a third uniform array: "affected by shelter" and "affected by
gust/warp". Long swells get the first, short ripples the second. Waves with neither flag, and the
sheltered ones, must be evaluated identically in JS.

## Shelter

Inside a harbour or behind a wall, swells should be smaller. Multiply swell amplitude by a smooth
function of position (for example 0.4 inside a radius, 1 outside). Put the same function in JS.

## Relief without displacement

At low angles a flat plane shows no crest hiding the trough behind it. Fake it: shift the shading
point along the view direction by the swell height,
`P.xz += V.xz * swellHeight(P.xz) / max(V.y, 0.3)`, before evaluating the full wave field. Fade the
shift out where the pixel footprint is larger than about a metre.

## Ring ripples (clicks, splashes)

Add a few radial packets on top: a sine under a Gaussian envelope that travels outward and decays.
Keep the analytic slope so the normal is right. Store position, start time and strength in a small
uniform array and reuse slots round-robin. Mirror the formula in JS so floating objects react.

## JavaScript parity

Write `waveAt(x, z, t, kMax)` that returns height and both slopes using the same table. `kMax`
skips waves shorter than the object. Any term in the shader's height that a floating object should
feel must be in this function with the same constants. When you change a constant in one place,
change it in the other in the same edit.
