---
tags: [threejs-procedural-trees]
max_turns: 40
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I already have a three.js garden scene (r160, plain MeshStandardMaterial everywhere, one directional light with shadows on). Give me two functions I can drop in: makeCypress(x, z, height) for tall thin italian cypresses and makeHedge(x0, z0, x1, z1, height) for a clipped box hedge between two points. They should look like real plants up close, sway a little in wind, and not need any image files. Tell me what uniforms I have to update each frame.
