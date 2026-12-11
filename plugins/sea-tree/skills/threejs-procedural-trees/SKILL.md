---
name: threejs-procedural-trees
description: Builds realistic trees, shrubs, palms, conifers, vines, grasses, flowers and potted plants in Three.js entirely from code, with real branch structure, procedural bark, tens of thousands of individual leaves, soft volumetric shading, light shining through foliage, wind sway and proper shadows, using no textures or downloaded models. Ships a ready module with fifteen species (olive, oak, birch, willow, stone pine, spruce, cypress, date palm, boxwood, lavender, bougainvillea, agave, fern, grass, flowers). Use this skill whenever the user wants trees, a forest, a garden, a park, bushes, hedges, ivy, flowers or any vegetation in a Three.js or WebGL scene, asks to make trees or plants "more realistic", or complains that trees look like cones, lollipops, blobs or low-poly placeholders, or that trunks look like plastic pipes, even if they do not say "procedural".
license: MIT
---

# Procedural trees and plants with real leaves (Three.js)

A cone on a cylinder reads as a placeholder. A plant reads as real when four things are true:

1. **It has structure.** A trunk that tapers and twists, limbs that fork, twigs at the ends, roots
   that grip the ground.
2. **It has individual leaves.** Thousands of small surfaces catching light at different angles,
   with gaps between them. Not a shell, not a blob.
3. **It is lit like a volume.** Bright on the sun side, dark inside the crown, glowing at the
   edges when the sun is behind it.
4. **Its wood is not a pipe.** Bark has furrows, plates, rings or scars, and branches grow out of
   their parents instead of being stuck onto them.

All of it is cheap in Three.js with one idea: build a small **sprig** (a twig carrying about a
dozen leaves) as real geometry, and place thousands of copies with `InstancedMesh`. No textures, no
alpha-tested cards, no model files.

## Start from the module

`references/plants-module.md` holds a working ES module (Three.js r160) with the whole toolkit and
fifteen species, as one code block. Save that block as `plants.js`, unchanged (copy it out with a
tool rather than retyping it), and use it directly:

```js
import { createPlantKit } from './plants.js';
const kit = createPlantKit({ scene, sunDir, sunColor });  // sunColor = light colour * intensity / PI
kit.plant('olive', x, z);                                  // returns a THREE.Group you can move or scale
kit.plant('cypress', x, z, { height: 8 });
kit.update(dt);                                            // every frame: advances the wind
```

`references/gallery-page.md` holds a page that shows every species side by side. Save it next to
`plants.js` and open it through a local web server.

The module and the page import `three` and `three/addons/` as bare module names, so the page that
loads them needs an import map (or the project's bundler) that resolves both to Three.js release
0.160.

If the project must be a single HTML file, paste the module's contents into the page's module
script and drop the `export`. If only one or two species are needed, keep the toolkit and delete
the other entries from `species` and `SPRIG`.

When a species is missing, do not fall back to a green ball. Add it: `kit.tools` exposes the
builders, and `references/species.md` explains how each existing species is specified and how to
derive a new one.

## The parts

### Sprig geometry

One sprig per species along local `+Y` with unit length: a thin twig and leaves attached the way
the real plant attaches them (opposite pairs, alternating, a fan, a tuft, a comb). Each leaf is one
quad folded along its midrib, so it has two faces at slightly different angles. Vertices carry a
base-to-tip colour gradient. Long shapes (palm fronds, grass, agave) are strips through a curve.

Leaf shape and arrangement are what make a species recognisable up close, so spend effort here.

### Branches

`growTree` grows branches recursively as point lists with radii and skins them as tapered tubes
with parallel-transported frames. A species is a small table: one row for the trunk and one per
branching level (how many forks at the end, how many side shoots and where, the angle from the
parent, length, taper, wobble, how much it climbs or droops).

Three rules keep wood from looking assembled from pipes. `references/branches-and-bark.md` has the
details.

- **A trunk flows into its leader.** The first fork of a `leader` level is skinned as the same
  tube as its parent. A trunk that ends in a flat cut with thinner limbs sprouting from the cut is
  the most common tell of a generated tree.
- **Branches start inside their parent**, never thicker than the parent at that point, with a
  slight swelling where a side shoot leaves.
- **The base grips the ground.** Flare the trunk in a few lobes (buttresses), not evenly (a
  skirt), add short root tubes running out and down, and start the trunk below ground level.

Plants that hide their branching (cypress, clipped shrubs) skip the grower: `blob` scatters
sprigs in an ellipsoid shell, and the cypress places them on a column envelope, each over a dark
core so you cannot see through. Plants that grow from one point (palms, agaves, ferns, grasses)
use `rosette`: young leaves upright in the centre, old ones leaning out.

### Bark

`barkMat` patches a standard material with a procedural colour and relief. The tube stores, per
vertex, the angle around the branch, the distance along it and the radius; the shader turns those
into a point on a cylinder and samples 3D noise there, so the pattern wraps with no seam and
follows the branch as it bends. Four types: furrowed (olive, oak), birch (white with dark scars),
plated (pine) and ringed (palm). Relief comes from perturbing the normal with screen-space
derivatives of the same height value, so no normal map is needed.

### Placing sprigs

For every sprig choose a position, a direction (a mix of the branch tangent, a random vector,
"outward from the crown" and up or down), a scale, a tint and a wind phase. Store the **crown
normal**, the direction from the crown's centre to the sprig, as a per-instance attribute. Darken
sprigs that sit deep in the crown through the instance colour. That costs nothing and is most of
the perceived depth.

### The foliage material

`foliage` patches `MeshStandardMaterial`, so lighting, shadows and fog keep working. Four
additions:

1. **Crown normal.** Blend each leaf's normal halfway toward the crown normal. Leaves keep their
   sparkle but the canopy shades as one rounded volume.
2. **Undo the back-face flip.** With `DoubleSide`, Three.js flips the normal on back faces, which
   would cancel the crown normal for half the leaves.
3. **Two-sided colour.** Many leaves are paler underneath (olive is silver).
4. **Translucency.** An emissive term when the sun is behind the leaf: the glow at the edge of a
   backlit tree.

Wind is in the vertex stage: a whole-plant bend that grows with height squared, plus a fast
flutter at each sprig's tip, phased per instance. The same bend is applied to the wood, and both
leaves and wood have a matching depth material, so branches move with their leaves and shadows
move with both. Details: `references/foliage-material.md`.

### Shadows

Let foliage both cast and receive shadows. Leaves shadowing each other is the other half of the
depth. Leaves are small, so shadow texels must be a few centimetres: a 4096 map over a 30 to 80 m
frustum works. A blurry 1024 map over 200 m makes every crown flat.

## Composing a scene

One species repeated at one size looks planted by a script. Real planting has layers and
variation.

- **Layers.** Canopy trees, then shrubs, then ground plants (grass, ferns, flowers) around their
  feet. A tree on bare ground looks pasted on.
- **Variation.** Vary `scale` or `height` by 20 to 30 percent and never align trunks on a grid
  unless it is an orchard or an avenue. Each call already uses fresh random numbers.
- **Fit the place.** Olive, cypress, stone pine, date palm, lavender, bougainvillea and agave say
  Mediterranean. Birch, spruce and fern say north. Willow says water's edge. Mixing them at
  random says nothing.
- **Ground contact.** Give a tree a soil bed or grass at its base, a few stones, fallen leaves.

## Budget

Count triangles per frame as `sprigs * triangles per sprig * passes`. A scene with shadows renders
foliage twice, and three times with a planar reflection. The gallery's fifteen plants are about
1.2 million triangles and run at well over 60 frames per second on a mid-range desktop GPU; this
was not measured on phones or integrated graphics. Scale counts with the kit's `quality` option
and lower it on small screens.

For a forest, do not place a hundred hero trees. Keep full detail near the camera, lower `quality`
for a second kit used in the distance, and let fog do the rest.

## Check your work by looking

Render and inspect three views before calling it done:

- **Close on the trunk.** Bark has relief, the trunk flows into its limbs, roots meet the ground.
- **Close on the crown**, sun to the side. Individual leaves, gaps, branches through the gaps, a
  dark interior and a bright rim.
- **Far**, whole plant in frame. The silhouette alone should say which species it is.

If a browser tool is available, take these screenshots yourself. A hidden or background tab does
not run `requestAnimationFrame`, so expose a `tick(dt)` function (the gallery does) and call it a
few times before capturing.

## Known traps

| You see | Cause | Fix |
|---|---|---|
| Trunk ends in a cut with limbs stuck on, or a sleeve where the main limb begins | Leader built as a separate tube | Skin trunk and leader as one tube |
| Trunk base looks like a skirt or a trumpet | Uniform flare | Flare in a few lobes and add root tubes |
| Trunk looks like a painted pipe | Flat colour, no relief | Bark material; check the tube writes angle, distance and radius |
| A line runs up one side of the trunk | Bark sampled from a wrapped angle | Sample noise at (cos, sin) of the angle, not the angle |
| Crown looks flat, like a painted ball | No self-shadowing, or no inner darkening | Receive shadows on foliage; darken inner sprigs |
| Half the leaves are black on the lit side | Back-face normal flip fighting the crown normal | Reset `normal` after `normal_fragment_begin` |
| Tree is a solid shell with no gaps | Sprigs only on the surface, no visible branches | Place along real branches; vary depth |
| Shrub shows a dark ball underneath | Shell open at the bottom over an exposed core | Scatter all the way round, shrink and lower the core |
| Conifer is a bare skeleton | Too few sprays for the branch count | More side shoots and larger sprays before more needles per spray |
| Shadows stand still under a swaying tree | Shadow pass uses an unpatched depth material | `customDepthMaterial` with the same wind code, for leaves and for wood |
| Leaves slide along their branches in wind | Foliage bends, wood does not | Apply the same bend to the wood |
| Second tree has wrong shading | Shared geometry carrying another tree's per-instance attribute | Clone the sprig geometry per `InstancedMesh` |
| Frame rate collapses | Foliage counted once, rendered three times | Do the budget with passes included |
| Shadow of the crown is a blob | Shadow texels larger than leaves | Tighten the shadow frustum, raise map size |

## Reference files

- `references/species.md`: all fifteen species as parameter tables, and how to design a new one.
- `references/branches-and-bark.md`: the grower, junctions, roots, and the bark shader.
- `references/foliage-material.md`: the foliage shader patch and wind.
- `references/plants-module.md`: the module, as one code block to save as `plants.js`.
- `references/gallery-page.md`: a page showing every species side by side, to save next to it.
