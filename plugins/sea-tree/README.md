# sea-tree

Two skills that teach Claude to build realistic water and vegetation in Three.js, from code alone:
no textures, no model files, no simulation.

| Skill | What Claude learns to build |
|---|---|
| `threejs-realistic-sea` | Sea, lake, pool or lagoon on one flat plane: a clear bottom you can see, refraction shimmer, caustics, depth colour, live reflections, a sun road, floating objects that ride the waves. |
| `threejs-procedural-trees` | Trees and plants with real branch structure, procedural bark, tens of thousands of individual leaves, volumetric shading, light through foliage and wind. Fifteen species. |

Install in Claude Code 2.1.275 or later:

```
/plugin install sea-tree --marketplace CodeByPinar/sea-tree-skills
```

After that there is nothing to call. Describe what you want ("add a clear lagoon to this scene", "replace these
cone trees with a real olive tree") and Claude loads the matching skill.

This folder holds instructions only. The working code each skill starts from (a starter page for the
sea, a plant module and a gallery page) is embedded in the skills' reference files as code blocks,
and the same files are kept in runnable form in the `examples` folder of the repository.

Written and tested against Three.js r160 on a desktop GPU. Screenshots, the module's options and
the limits are in the repository's main readme.

License: MIT.
