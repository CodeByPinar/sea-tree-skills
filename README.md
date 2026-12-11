# sea-tree-skills

Two skills that teach Claude to build realistic water and vegetation in Three.js, from code alone:
no textures, no model files, no simulation.

**English** · [Türkçe](README.tr.md)

![A lagoon with a stone bridge, palm island, windmill and overwater villas, all drawn in real time](docs/images/showcase-lagoon.jpg)

<sub>The scene these methods were developed in, running in real time in a browser. The scene itself
is not part of this repository; see [What the pictures show](#what-the-pictures-show).</sub>

## Contents

- [What this is](#what-this-is)
- [Skill 1: realistic sea on a flat plane](#skill-1-realistic-sea-on-a-flat-plane)
- [Skill 2: procedural trees and plants](#skill-2-procedural-trees-and-plants)
- [Install](#install)
- [Use](#use)
- [Run the demos](#run-the-demos)
- [Performance](#performance)
- [Repository layout](#repository-layout)
- [Test cases](#test-cases)
- [Limits](#limits)
- [What the pictures show](#what-the-pictures-show)
- [Contributing](#contributing)
- [Privacy](#privacy)

## What this is

A skill is a folder of instructions that Claude reads on its own when a task calls for it. Once
these are installed you do not invoke anything: ask for "a sea in my scene" or say "these trees look
like cones", and Claude picks up the matching skill, starts from its working example and follows
its build order.

| Skill | What Claude learns to build |
|---|---|
| [`threejs-realistic-sea`](plugins/sea-tree/skills/threejs-realistic-sea/SKILL.md) | Sea, lake, pool or lagoon on one flat plane: a clear bottom you can see, refraction shimmer, caustics, depth colour, live reflections, a sun road, floating objects that ride the waves. |
| [`threejs-procedural-trees`](plugins/sea-tree/skills/threejs-procedural-trees/SKILL.md) | Trees and plants with real branch structure, procedural bark, tens of thousands of individual leaves, volumetric shading, light through foliage and wind. Ships a module with fifteen species. |

Each skill contains:

- `SKILL.md`: the core of the method, the order to build it in, and how to check the result.
- `references/`: the details and a table of known traps (symptom, cause, fix). Claude reads these
  only when it needs them.
- Working code to start from, embedded in `references/` as code blocks. The same files are kept in
  runnable form in [`examples/`](examples/).

## Skill 1: realistic sea on a flat plane

Convincing water does not need a displaced mesh. What the eye reads as water is two images blended
by viewing angle, and both can be drawn on a single flat plane by one fragment shader.

<table>
<tr>
<td width="33%"><img src="docs/images/layers-underwater.jpg" alt="Underwater layer alone: the bottom, a mosaic and shadows, with no reflections"><br><sub><b>Underwater layer alone.</b> What you see looking down: the bottom, bent by the waves, tinted by depth, with caustics and real shadows.</sub></td>
<td width="33%"><img src="docs/images/layers-surface.jpg" alt="Surface layer alone: a dark mirror with the bridge reflected and the sun's glitter"><br><sub><b>Surface layer alone.</b> What you see looking across: a mirror of the sky and of everything above the water, plus the sun's glitter.</sub></td>
<td width="33%"><img src="docs/images/layers-full.jpg" alt="Both layers blended into finished water"><br><sub><b>Blended by Fresnel.</b> Steep views show mostly the first layer, grazing views mostly the second.</sub></td>
</tr>
</table>

### The eight rules the skill teaches

1. **One wave table, read by both the shader and JavaScript.** The shader uses it for the normal,
   JavaScript uses it to bob and tilt boats. If the two drift apart, boats slide against the waves.
2. **Fade what a pixel cannot resolve, and keep it as roughness.** Waves smaller than a pixel are
   faded out, and the energy removed becomes roughness. This is what makes far water dark and
   textured instead of a perfect mirror of the horizon.
3. **The underwater layer is mathematics, not a render.** The view ray is refracted and intersected
   with a seabed height function and a list of boxes. That gives true parallax with no smearing.
4. **Depth colour comes from absorption.** Light is attenuated per channel along its whole path, so
   shallow sand stays pale, two metres is turquoise and ten metres is blue.
5. **Caustics come from the same waves.** They are computed from the curvature of the wave sum, so
   they are always in step with the surface.
6. **The seabed reads the real shadow map.** Bridges and boats cast shadows on the bottom.
7. **The surface is a planar reflection plus a physical glint.** The sun road comes from the wave
   slope distribution, not from a `pow()` highlight.
8. **Floating objects use the JavaScript wave sum.** A depth-only lid keeps water out of open hulls.

<table>
<tr>
<td width="50%"><img src="docs/images/showcase-sun-road.jpg" alt="Low view across the lagoon toward the sun, with a glittering sun road and a moored boat"><br><sub>The sun road and the mirrored bridge, seen from low over the water.</sub></td>
<td width="50%"><img src="docs/images/showcase-atoll.jpg" alt="The whole atoll from above: pale lagoon, reef ring and deep blue ocean"><br><sub>Depth colour by absorption: pale sand, turquoise lagoon, deep blue beyond the reef.</sub></td>
</tr>
</table>

### What ships with it

[`sea-starter.html`](examples/sea-starter.html) is one page of about
330 lines with every piece wired together: wave table, analytic floor, absorption, caustics, the
shadow lookup, the mirror pass, roughness, the sun glint and one floating crate. Inside the skill it
is embedded as a code block in
[`starter-page.md`](plugins/sea-tree/skills/threejs-realistic-sea/references/starter-page.md), and
Claude is told to save it as a file and grow it instead of starting from an empty file.

<table>
<tr>
<td width="50%"><img src="docs/images/sea-starter.jpg" alt="The starter page: a pier, a floating crate and a checkered patch of seabed under clear water"><br><sub>The starter page as it ships.</sub></td>
<td width="25%"><img src="docs/images/sea-starter-underwater.jpg" alt="Starter page, underwater layer only"><br><sub>Key <kbd>2</kbd>: underwater layer.</sub></td>
<td width="25%"><img src="docs/images/sea-starter-surface.jpg" alt="Starter page, surface layer only"><br><sub>Key <kbd>3</kbd>: surface layer.</sub></td>
</tr>
</table>

Reference files: [waves](plugins/sea-tree/skills/threejs-realistic-sea/references/waves.md),
[underwater layer](plugins/sea-tree/skills/threejs-realistic-sea/references/underwater-layer.md),
[surface layer](plugins/sea-tree/skills/threejs-realistic-sea/references/surface-layer.md),
[pitfalls](plugins/sea-tree/skills/threejs-realistic-sea/references/pitfalls.md).

## Skill 2: procedural trees and plants

![Fifteen plants side by side: eight trees and seven shrubs and ground plants](docs/images/plants-all.jpg)

A cone on a cylinder reads as a placeholder. The skill teaches one idea that fixes it: build a small
**sprig** (a twig carrying about a dozen leaves) as real geometry, and place thousands of copies
with `InstancedMesh`. Around that idea it adds:

- **Structure.** Branches grow recursively and are skinned as tapered tubes. A trunk flows into its
  main limb as one tube, side branches start inside their parent, and the base grips the ground
  with lobed buttresses and roots.
- **Bark.** A procedural colour and relief sampled on a cylinder around each branch, so the pattern
  has no seam and follows the branch as it bends. Four types: furrowed, birch, plated and ringed.
- **Volume.** Every sprig stores the direction from the crown's centre. Leaf normals are blended
  toward it, inner sprigs are darkened, and leaves glow when the sun is behind them.
- **Wind in every pass.** Leaves and wood bend with the same function, in the colour pass and in
  the shadow pass, so branches move with their leaves and shadows move with both.

### The fifteen species

The caption under each picture is the name you pass to `kit.plant()`.

<table>
<tr>
<td width="25%"><img src="docs/images/tree-olive.jpg" alt="Olive tree"><br><sub><code>olive</code></sub></td>
<td width="25%"><img src="docs/images/tree-oak.jpg" alt="Oak tree"><br><sub><code>oak</code></sub></td>
<td width="25%"><img src="docs/images/tree-birch.jpg" alt="Birch tree"><br><sub><code>birch</code></sub></td>
<td width="25%"><img src="docs/images/tree-willow.jpg" alt="Weeping willow"><br><sub><code>willow</code></sub></td>
</tr>
<tr>
<td><img src="docs/images/tree-stone-pine.jpg" alt="Stone pine"><br><sub><code>stonePine</code></sub></td>
<td><img src="docs/images/tree-spruce.jpg" alt="Spruce"><br><sub><code>spruce</code></sub></td>
<td><img src="docs/images/tree-cypress.jpg" alt="Cypress"><br><sub><code>cypress</code></sub></td>
<td><img src="docs/images/tree-date-palm.jpg" alt="Date palm"><br><sub><code>datePalm</code></sub></td>
</tr>
</table>

<table>
<tr>
<td width="14%"><img src="docs/images/plant-boxwood.jpg" alt="Clipped boxwood"><br><sub><code>boxwood</code></sub></td>
<td width="14%"><img src="docs/images/plant-lavender.jpg" alt="Lavender"><br><sub><code>lavender</code></sub></td>
<td width="14%"><img src="docs/images/plant-bougainvillea.jpg" alt="Bougainvillea"><br><sub><code>bougainvillea</code></sub></td>
<td width="14%"><img src="docs/images/plant-agave.jpg" alt="Agave"><br><sub><code>agave</code></sub></td>
<td width="14%"><img src="docs/images/plant-fern.jpg" alt="Fern"><br><sub><code>fern</code></sub></td>
<td width="14%"><img src="docs/images/plant-grass.jpg" alt="Grass tufts"><br><sub><code>grass</code></sub></td>
<td width="14%"><img src="docs/images/plant-flowers.jpg" alt="Wildflowers: daisies, poppies and cornflowers"><br><sub><code>flowers</code></sub></td>
</tr>
</table>

<img src="docs/images/bark-olive.jpg" alt="Close view of an olive trunk: furrowed bark, a trunk that flows into its limbs, roots gripping the ground" width="60%">

<sub>Close on the trunk: furrowed bark with relief, a trunk that flows into its limbs, roots that
meet the ground.</sub>

### The module

[`plants.js`](examples/plants.js) is an ES module (Three.js r160) of
about 680 lines. Inside the skill it is embedded as a code block in
[`plants-module.md`](plugins/sea-tree/skills/threejs-procedural-trees/references/plants-module.md).
You can use it without Claude:

```js
import { createPlantKit } from './plants.js';

const kit = createPlantKit({ scene, sunDir, sunColor });   // sunColor = light colour * intensity / PI
kit.plant('olive', 0, 0);                                  // returns an Object3D
kit.plant('cypress', 4, -2, { height: 8 });
kit.plant('lavender', 1.5, 2);

function frame(dt) {
  kit.update(dt);                                          // advances the wind
  renderer.render(scene, camera);
}
```

| `createPlantKit` option | Default | Meaning |
|---|---|---|
| `scene` | required | Where plants are added. |
| `sunDir`, `sunColor` | required | Direction to the sun and its colour, used for translucency. |
| `quality` | `1` | Scales leaf counts. Lower it on small screens or for distant plants. |
| `wind` | `1` | Wind strength. |
| `seed` | fixed | Seed for the random numbers, so a scene is reproducible. |

`kit.plant(name, x, z, opts)` accepts `y` and `yaw` for every species, and size options such as
`scale`, `height`, `radius` or `count` depending on the species.
[`species.md`](plugins/sea-tree/skills/threejs-procedural-trees/references/species.md) describes each species. `kit.species` is
the list of names, and `kit.toolkit` exposes the building functions for adding a species that is not there.

Reference files: [species](plugins/sea-tree/skills/threejs-procedural-trees/references/species.md),
[branches and bark](plugins/sea-tree/skills/threejs-procedural-trees/references/branches-and-bark.md),
[foliage material](plugins/sea-tree/skills/threejs-procedural-trees/references/foliage-material.md).

## Install

**Claude Code, as a plugin (recommended).** Type these inside Claude Code:

```
/plugin install sea-tree --marketplace CodeByPinar/sea-tree-skills
```

That one line needs Claude Code 2.1.275 or later. On older versions use two steps:

```
/plugin marketplace add CodeByPinar/sea-tree-skills
/plugin install sea-tree@sea-tree-skills
```

**Claude Code, by hand.** Copy the skill folder you want:

- From: `plugins/sea-tree/skills/threejs-realistic-sea/` in this repository
- For all your projects, to: `~/.claude/skills/threejs-realistic-sea/`
- For one project, to: `<project>/.claude/skills/threejs-realistic-sea/`

**claude.ai and the desktop app, as skill files.** Download the file for the skill you want and
upload it where you manage your skills in Claude. Uploading custom skills depends on your plan and,
in an organization, on what your admin allows.

- [`threejs-realistic-sea.skill`](https://github.com/CodeByPinar/sea-tree-skills/releases/latest/download/threejs-realistic-sea.skill)
- [`threejs-procedural-trees.skill`](https://github.com/CodeByPinar/sea-tree-skills/releases/latest/download/threejs-procedural-trees.skill)

Each file is a zip of the skill folder (instructions and references, with the working code embedded
in the references; no test cases). All releases are on the [releases page](https://github.com/CodeByPinar/sea-tree-skills/releases).

**claude.ai and the desktop app, as a marketplace.** Go to Customize > Plugins > Add > Add
marketplace and enter `CodeByPinar/sea-tree-skills`.

## Use

There is nothing to call. Describe what you want and Claude loads the skill when it fits. Requests
like these trigger them:

- "Add a clear lagoon to this Three.js scene. I want to see the sand and the pier legs under water."
- "My water looks like a mirror at the horizon and the sun highlight is a white blob. Fix it."
- "Make the boat bob on the waves instead of floating at a fixed height."
- "Replace these cone trees with a real olive tree. No textures or model files."
- "Plant a Mediterranean garden: cypress, olive, lavender, some agave."
- "The shadows under my trees stay still while the leaves move."

## Run the demos

The pages in `examples/` load Three.js from a CDN, so they need a local web server and an internet
connection:

```
python -m http.server 8000
```

Then open:

- `http://localhost:8000/examples/sea-starter.html`
- `http://localhost:8000/examples/plant-gallery.html`

In the sea starter, keys <kbd>1</kbd>, <kbd>2</kbd> and <kbd>3</kbd> switch between the full image,
the underwater layer alone and the surface layer alone. In the plant gallery, the buttons at the
top fly the camera to a species.

## Performance

Measured on one desktop machine with an RTX 5060, in a Chromium-based browser:

| Scene | Load | Frame time |
|---|---|---|
| Plant gallery, all fifteen plants with shadows | about 1.2 million triangles | about 2 ms |
| The full lagoon scene in the pictures | water, mirror pass, shadows, clouds, vegetation | 8 to 10 ms at about 1950 × 1300 |

Nothing here was measured on phones or integrated graphics. Foliage is rendered once per pass, so a
scene with shadows draws it twice and a scene with a planar reflection draws it three times; the
tree skill tells Claude to budget for that.

## Repository layout

```
sea-tree-skills/
├── .claude-plugin/              marketplace manifest
├── plugins/sea-tree/            the plugin: Markdown and an icon only
│   ├── .claude-plugin/          plugin.json, icon.png
│   └── skills/
│       ├── threejs-realistic-sea/
│       │   ├── SKILL.md
│       │   └── references/      waves, underwater layer, surface layer, pitfalls, starter page
│       └── threejs-procedural-trees/
│           ├── SKILL.md
│           └── references/      species, branches and bark, foliage material, module
├── evals/                       test cases: 2 for the sea skill, 3 for the tree skill
├── examples/                    runnable code: sea-starter.html, plants.js, plant-gallery.html
├── tools/                       scripts that embed examples/ into the references and check the plugin's wording
├── docs/images/                 the pictures in this README
├── CONTRIBUTING.md
└── LICENSE
```

## Test cases

Each skill has test cases under `evals/` at the repository root: a prompt, a description of a good
result and one grader file per check. They are kept outside the plugin folder because the Claude
directory does not accept test settings inside a plugin.

`claude plugin eval` looks for cases inside the plugin, so copy one skill's cases in first. With
Claude Code 2.1.269 or later, from the repository root:

```
cp -r evals/threejs-realistic-sea plugins/sea-tree/evals
claude plugin eval plugins/sea-tree --allow-tools Write,Edit,Bash
```

This runs each case with and without the plugin and reports the difference. These are real, billed
model runs. The copied folder is ignored by git. No results are recorded in this repository yet, so
how much the skills improve Claude's output has not been measured.

## Limits

- The methods were written and tested against Three.js r160. The hand-read shadow map and the
  shader chunk names depend on the version; other versions may need adapting.
- The sea method is for calm to moderate water seen from above. Storm seas, breaking waves and a
  camera that goes under water are out of scope. Because the water plane is opaque, everything
  below the surface must be described to the shader as a height function or a box.
- Fifteen species, weighted toward Mediterranean and temperate plants. Others have to be added
  with the toolkit.
- Tested on a desktop GPU only.

## What the pictures show

The pictures of the lagoon come from the scene these methods were worked out in, during one long
session with Claude. That scene is not in this repository. In those pictures the water is the
flat-plane method from the sea skill, and the vegetation uses the sprig-and-instancing method from
the tree skill. The stonework, boats, thatched roofs and clouds are scene-specific code that the
skills do not cover.

<table>
<tr>
<td width="50%"><img src="docs/images/showcase-villa.jpg" alt="An overwater villa with a thatched roof standing in clear turquoise water"><br><sub>Clear water over sand and reef, with the villa's shadow on the bottom.</sub></td>
<td width="50%"><img src="docs/images/showcase-beach.jpg" alt="A second overwater villa and jetty seen from the lagoon"><br><sub>The jetty and its mirror image at the waterline.</sub></td>
</tr>
</table>

The pictures of the starter page, the fifteen species and the bark close-up are the files in
`examples/`, exactly as they ship.

## Contributing

Pull requests are welcome for new species (acacia, poplar, fig), new kinds of water (river, marsh),
or a trap and its fix. What goes where, the quality bar and the routes for taking the skills to the
wider Claude ecosystem are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Privacy

The plugin is instructions only. It collects, stores and sends no data. See [PRIVACY.md](PRIVACY.md).

## License

[MIT](LICENSE).
