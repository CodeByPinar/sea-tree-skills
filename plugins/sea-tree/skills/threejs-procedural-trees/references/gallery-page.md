# Gallery page

A page that shows every species side by side. Save the code block below as `plant-gallery.html` next to `plants.js`. The buttons at the top fly the camera to a species, and `window.__demo.tick(dt)` renders a frame when the tab is hidden.

The page imports `three` and `three/addons/` as bare module names. Before it runs, put an import map where the comment in `<head>` marks the place. Open it through a local web server.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Procedural plant gallery</title>
<style>
  html, body { height: 100%; margin: 0; background: #9fc3e6; overflow: hidden; font: 13px/1.4 system-ui, sans-serif; }
  canvas { display: block; width: 100%; height: 100%; }
  #bar { position: absolute; left: 16px; right: 16px; top: 16px; display: flex; flex-wrap: wrap; gap: 6px; }
  #bar button { padding: 5px 10px; border-radius: 999px; border: 1px solid rgba(255, 255, 255, 0.35);
    background: rgba(20, 30, 24, 0.6); color: #f2f6ee; font: inherit; cursor: pointer; }
  #bar button:hover, #bar button:focus-visible { background: #f2c14e; color: #14201a; outline: none; }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="bar"></div>
<!-- Import map goes here: "three" and "three/addons/" must resolve to Three.js release 0.160 (build/three.module.js and examples/jsm/). -->
<script type="module">
// Every species in plants.js, side by side. Click a name to fly to it; drag to orbit.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { createPlantKit } from './plants.js';

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fc3e6);
scene.fog = new THREE.FogExp2(0x9fc3e6, 0.006);
const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 600);
camera.position.set(0, 7, 34);
const controls = new OrbitControls(camera, canvas);
controls.target.set(0, 3.5, -4);
controls.maxPolarAngle = 1.52;

const sunDir = new THREE.Vector3(0.5, 0.6, 0.62).normalize(), sunI = 3.3;
const sunColor = new THREE.Vector3(1, 0.95, 0.86).multiplyScalar(sunI / Math.PI);   // radiance of a white surface in direct sun
scene.add(new THREE.HemisphereLight(new THREE.Color(0.55, 0.9, 1.5), 0xb5a88a, 1.2));
const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.95, 0.86), sunI);
sun.position.copy(sunDir).multiplyScalar(80);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);                    // leaves are small: keep shadow texels to a few centimetres
Object.assign(sun.shadow.camera, { left: -44, right: 44, top: 22, bottom: -22, near: 10, far: 180 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
scene.add(sun);
const ground = new THREE.Mesh(new THREE.CircleGeometry(120, 64), new THREE.MeshStandardMaterial({ color: 0xb9ad8c, roughness: 1 }));
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
scene.add(ground);

const small = Math.min(window.innerWidth, window.innerHeight) < 600;
const kit = createPlantKit({ scene, sunDir, sunColor, quality: small ? 0.45 : 1 });

// [species, x, z, options, viewing distance]
const LAYOUT = [
  ['olive', -31, -4, {}, 9], ['oak', -22, -5, {}, 13], ['birch', -13, -4, {}, 13], ['willow', -4, -5, {}, 13],
  ['stonePine', 6, -5, {}, 15], ['spruce', 15, -4, {}, 15], ['cypress', 23, -4, { height: 7.5 }, 12], ['datePalm', 31, -4, {}, 13],
  ['boxwood', -18, 6, {}, 3.2], ['lavender', -12, 6, {}, 2.6], ['bougainvillea', -6, 6, {}, 4.5], ['agave', 0, 6, {}, 3],
  ['fern', 6, 6, {}, 2.8], ['grass', 12, 6, {}, 3], ['flowers', 18, 6, {}, 3],
];
const bar = document.getElementById('bar');
const goal = { pos: camera.position.clone(), tgt: controls.target.clone(), on: false };
const fly = (p, t) => { goal.pos.copy(p); goal.tgt.copy(t); goal.on = true; };
const all = document.createElement('button');
all.textContent = 'all'; all.onclick = () => fly(new THREE.Vector3(0, 7, 34), new THREE.Vector3(0, 3.5, -4));
bar.append(all);
for (const [name, x, z, opts, dist] of LAYOUT) {
  kit.plant(name, x, z, opts);
  const b = document.createElement('button');
  b.textContent = name;
  const h = dist * 0.32;
  b.onclick = () => fly(new THREE.Vector3(x + dist * 0.35, h + dist * 0.12, z + dist), new THREE.Vector3(x, h, z));
  bar.append(b);
}
controls.addEventListener('start', () => { goal.on = false; });

function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5)); renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize); resize();
function tick(dt) {
  kit.update(dt);
  if (goal.on) { camera.position.lerp(goal.pos, 0.08); controls.target.lerp(goal.tgt, 0.08); if (camera.position.distanceTo(goal.pos) < 0.02) goal.on = false; }
  controls.update();
  renderer.render(scene, camera);
}
const clock = new THREE.Clock();
(function loop() { requestAnimationFrame(loop); tick(Math.min(clock.getDelta(), 0.05)); })();
window.__demo = { tick, scene, camera, controls, renderer, kit, fly, LAYOUT };   // lets a test harness render frames while the tab is hidden
</script>
</body>
</html>
```
