# Branches, junctions, roots and bark

## Growing a branch

A branch is a list of points. Start with a position and a direction, then for each step:

```js
d.x += (rnd() - 0.5) * wobble;  d.z += (rnd() - 0.5) * wobble;   // wander
d.y += up - droop * (i / steps);                                  // climb, then sag toward the tip
d.normalize();  pos.addScaledVector(d, len / steps);
radius = r * (1 - (1 - taper) * i / steps);
```

`up` straightens a trunk; `droop` grows along the branch so the base leaves at the species' angle
and the tip hangs. An optional ceiling clamps upward growth for flat-topped crowns.

## Skinning

Each ring of the tube needs a frame (two vectors perpendicular to the direction). Do not rebuild
it from a fixed up vector at every ring: the frame flips when the branch passes vertical and the
tube pinches. Instead carry the frame forward, rotating it by the same rotation that takes the
previous direction to the current one (parallel transport).

Close the tip with a fan to one extra vertex. Leave the base open; it is underground or inside the
parent.

Sides: 16 for a trunk, 10 for main limbs, 5 to 7 for twigs. Twigs are a pixel or two wide and
their count is in the thousands; do not spend sides on them.

## Junctions

These three rules remove the "assembled from pipes" look.

**One tube for a trunk and its leader.** When a level has `leader: true`, the parent does not emit
its own tube. Its points and radii are handed to the first fork, which appends its own path and
skins the whole thing once. The trunk therefore bends into its main limb with continuous ridges
and bark. Leaders chain: trunk, limb and sub-limb can be one tube.

The symptom this fixes: a trunk that ends in a flat disc, with thinner limbs sprouting from the
middle of it, or a visible sleeve where a slightly wider limb begins.

**Bury the start.** Other forks start 0.6 radii back inside the parent's tip; side shoots start
0.3 radii inside the parent's surface. The junction line is then hidden inside the wood.

**Never thicker than the parent.** Clamp a side shoot's radius to 0.85 of the parent's radius at
that point, and reduce it further toward the parent's tip. Give side shoots a small collar
(`radius *= 1 + 0.4 * exp(-9 * distance)`), the swelling real branches have where they leave the
stem. Do not put a collar on end forks; there it reads as a sleeve.

## Trunk character

- **Ridges:** `radius *= 1 + gnarl * (0.6 sin(3a + 5s) + 0.35 sin(5a - 9s))`, with `a` the angle
  around and `s` the distance along. Olive 0.2, oak 0.12, birch 0.03.
- **Twist:** add `twist * s` to the angle so ridges spiral (old olives).
- **Buttress flare:** `radius *= 1 + flare * exp(-4.5 s) * (0.3 + 0.7 * (0.5 + 0.5 cos(n a))^2)`
  with `n` lobes. A flare without the lobe term widens the base evenly and looks like a skirt.
- **Roots:** for each lobe, a short tube from inside the trunk base running outward and down into
  the ground, curving sideways a little, tapering to nothing.
- **Start below ground.** The first point is 0.25 m under the surface.

## Wood moves with the leaves

The trunk and branches bend in the wind by the same function as the foliage, `k * y^2` with the
plant's `k`, or leaves visibly slide along their twigs. `Tubes.mesh(group, material, k)` writes
`k` into the fourth component of the bark attribute; pass the foliage material's
`userData.bendK`. The mesh also gets a depth material with the same bend, so branch shadows move.
See "Everything that moves must move in every pass" in `foliage-material.md`.

A rigid plant (a palm trunk, a cactus) passes `k = 0`.

## Bark

The tube writes one attribute per vertex: `(angle around, distance along, radius, wind k)`.

In the fragment shader, build a point on a cylinder,
`q = (cos(angle) * R, sin(angle) * R, distance)`, and sample 3D value noise at `q` scaled by
`(fa, fa, fv)`. Using cosine and sine of the angle, not the angle itself, is what removes the seam
where the angle wraps. `fa` much larger than `fv` stretches features along the branch.

From two octaves `n1, n2` make a ridge value `1 - |2 * (0.65 n1 + 0.35 n2) - 1|`, then a height:

| Type | Height | Colour |
|---|---|---|
| furrowed | `1 - smoothstep(0.62, 0.95, ridge)` | mix of furrow and face colour by height |
| birch | 1 minus dark scars (noise stretched *around* the trunk, plus larger patches) | white, scars dark |
| plated | `1 - smoothstep(0.55, 0.90, ridge)` | face colour varied per plate by `n2` |
| ringed | triangle wave of the distance along, jittered by `n1` | darker in the grooves |

Multiply by a fine noise for grain and mix in a little green by a low-frequency noise for moss.

**Relief without a normal map.** After the normal is computed, perturb it with screen-space
derivatives of the height:

```glsl
vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition);
vec3 r1 = cross(dpy, normal), r2 = cross(normal, dpx);
float det = dot(dpx, r1);
normal = normalize(abs(det) * normal - bump * sign(det) * (dFdx(h) * r1 + dFdy(h) * r2));
```

`bump` is the relief depth in metres: 0.012 for birch, 0.03 for oak and pine.

Declare the height variable at the top level of `main` (not inside braces) when you insert the
colour code, so the later normal code can read it.

| Preset | type | face | furrow | `fa` | `fv` | bump |
|---|---|---|---|---|---|---|
| olive | furrowed | `#8d7d69` | `#342c25` | 17 | 1.8 | 0.030 |
| oak | furrowed | `#6a5a4a` | `#2a231d` | 14 | 1.0 | 0.030 |
| grey (willow, spruce, cypress) | furrowed | `#7a7468` | `#3a3630` | 16 | 1.6 | 0.018 |
| birch | birch | `#e9e6dc` | `#2a2622` | 6 | 2 | 0.012 |
| pine | plated | `#a8683f` | `#3a2a20` | 7 | 2.6 | 0.035 |
| palm | ringed | `#9a8468` | `#4a3c2c` | 5 | 7.5 | 0.030 |
