---
tags: [threejs-realistic-sea]
max_turns: 40
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

My three.js ocean is a big PlaneGeometry with a ShaderMaterial. Close to the camera it looks ok but toward the horizon it turns into a perfect mirror of the sky, same pale colour as the sky, and it flickers when the camera moves. Also the sun reflection is one round white blob. How do I fix this? Show me the shader changes, I sum 8 sine waves for the normal and use pow(dot(R,L), 200.0) for the sun.
