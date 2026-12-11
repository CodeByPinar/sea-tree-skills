# The foliage material

Base: `MeshStandardMaterial({ vertexColors: true, side: DoubleSide, roughness })`. Final leaf
colour is vertex colour (gradient within the sprig) times instance colour (tint and inner
darkening). Everything below is added in `onBeforeCompile` by replacing shader chunks. The chunk
names are those of Three.js r160 and differ in other releases, so keep to that release.

Set `material.customProgramCacheKey` to a constant string so all foliage materials share one
compiled program while keeping their own uniform values.

## Per-instance attribute

`aCrown` is a `vec4` `InstancedBufferAttribute`: its first three components are the unit vector from the crown centre to
the sprig, in the mesh's local space; `w` is a random phase for wind.

An instanced attribute belongs to the geometry, so each `InstancedMesh` needs its own clone of the
sprig geometry. Sharing one geometry between two trees gives the second tree the first tree's
crown normals.

## Vertex stage

**Crown normal**, after the `defaultnormal_vertex` chunk:

```glsl
transformedNormal = normalize(mix(transformedNormal, normalMatrix * vec3(aCrown), 0.5));
```

A blend of 0.5 keeps leaf-level variation. Raise it toward 0.8 for dense, smooth crowns (clipped
hedges), lower it for sparse, twiggy ones.

**Wind**, replacing the `project_vertex` chunk. Apply the instance matrix first so the offset is
in the plant's space, then add a whole-plant bend and a per-sprig flutter:

```glsl
// shared by leaves and wood
float windGust(vec3 treePos, float y){ return 0.6*sin(t*0.8 + treePos.x*0.31 + treePos.z*0.17) + 0.4*sin(t*1.9 + treePos.x*0.7 + y*0.25); }
vec2  windBend(vec3 treePos, float y, float k){ float h = max(y, 0.0); return vec2(0.8, 0.6) * windGust(treePos, y) * k * h*h * wind; }

float fl = sin(t*5.3 + aCrown.w + pos.y*2.0) * flutter * wind * clamp(position.y, 0.0, 1.0);
pos.xz += windBend(vec3(modelMatrix[3]), pos.y, bend / (height*height)) + aCrown.xz * fl;
pos.y  += fl * 0.6;
```

- `modelMatrix[3]` is the plant's position, so each plant sways on its own phase.
- `position.y` is the vertex's height within the sprig (0 at the base, 1 at the tip), so tips
  flutter and bases stay attached to the branch.
- `k = bend / height^2` is the plant's one wind number. The bend at height `y` is `k * y^2`.

### Everything that moves must move in every pass

Wind is a vertex displacement, and Three.js draws shadows with a different material from the one
you patched. Unless you act, three things go wrong together, and people notice all three:

1. **Shadows stand still** under a swaying tree. The shadow pass uses a plain depth material.
   Give every foliage `InstancedMesh` a `customDepthMaterial`: a
   `MeshDepthMaterial({ depthPacking: RGBADepthPacking })` patched with the *same* vertex code and
   the *same* uniform objects.
2. **Leaves slide off their branches.** Apply `windBend` to the wood too, with the same `k`. The
   module stores `k` in the fourth component of the bark attribute, so one shared bark material
   serves trees of different stiffness.
3. **Branch shadows stand still** while branches move. The wood needs its own patched depth
   material as well.

Put the displacement in one GLSL string and use that string in all four places (foliage colour,
foliage depth, wood colour, wood depth). Four hand-copied versions will drift apart.

To check it, do not trust your eye on a still frame. Point the camera at a patch of ground that
holds only shadow, read the pixels at two times, and count how many changed; then remove the
custom depth materials and repeat. The second count should be zero. With all fifteen plants in view this gave
about a third of the pixels changing with the materials and none without (wind exaggerated five
times for the test).

## Fragment stage

**Two-sided colour**, after the `color_fragment` chunk:

```glsl
if(!gl_FrontFacing) diffuseColor.rgb = mix(diffuseColor.rgb, uBack * dot(diffuseColor.rgb, vec3(1.15)), uBackMix);
```

Scaling the back colour by the leaf's own brightness preserves the inner darkening.

**Undo the normal flip**, after the `normal_fragment_begin` chunk:

```glsl
normal = normalize(vNormal);
```

**Translucency**, after the `emissivemap_fragment` chunk:

```glsl
vec3 Lv = normalize((viewMatrix * vec4(uSunDir, 0.0)).xyz);
float back = pow(max(dot(-normalize(vViewPosition), Lv), 0.0), 3.0);
totalEmissiveRadiance += diffuseColor.rgb * uSunColor * uTrans * (0.9*back + 0.35*max(dot(-normal, Lv), 0.0));
```

The first term lights leaves when you look toward the sun through them; the second lights leaves
facing away from the sun. Because it multiplies the already darkened leaf colour, inner leaves
glow less, which stands in for the shadowing this term ignores.

`uSunColor` should be the radiance a white surface would have in direct sun (light colour times
intensity divided by pi in recent Three.js), so the term follows time of day.

## Bark

Bark has its own material and its own reference: see `branches-and-bark.md`.

## Typical values

| Plant | roughness | translucency | bend (m) | flutter (m) |
|---|---|---|---|---|
| Cypress, conifers | 0.8 | 0.10 | 0.07 | 0.006 |
| Olive | 0.5 | 0.22 | 0.03 | 0.012 |
| Broadleaf (oak, citrus) | 0.45 | 0.35 | 0.03 | 0.012 |
| Birch, poplar | 0.5 | 0.50 | 0.06 | 0.030 |
| Willow | 0.5 | 0.40 | 0.10 | 0.030 |
| Palm fronds | 0.5 | 0.30 | 0.08 | 0.020 |
| Agave, boxwood | 0.35 | 0.15 | 0 | 0.002 |
| Flower bracts | 0.7 | 0.55 | 0.015 | 0.012 |
| Grass, fern, flowers | 0.6 | 0.40 | 0 | 0.015 |
