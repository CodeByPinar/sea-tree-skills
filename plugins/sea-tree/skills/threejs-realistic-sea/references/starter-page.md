# Starter page: flat-plane sea

The complete starter page as one HTML file. Save the code block below as `sea-starter.html`, unchanged, then grow it. Copy the block out with a tool rather than retyping it: it is long, and one dropped line breaks the shader.

The page imports `three` and `three/addons/` as bare module names. Before it runs, put an import map where the comment in `<head>` marks the place (or let the project's bundler resolve them). Open it from a locally served folder, not straight from the file system.

Keys 1, 2 and 3 switch between the full image, the underwater layer alone and the surface layer alone. The page keeps a `__demo` handle whose `tick(dt)` renders one frame, for when the tab is hidden.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Flat-plane sea starter</title>
<style>
  html, body { height: 100%; margin: 0; background: #071a2c; overflow: hidden; }
  canvas { display: block; width: 100%; height: 100%; }
  #hint { position: absolute; left: 16px; top: 16px; padding: 8px 12px; border-radius: 8px;
    background: rgba(7, 26, 44, 0.6); color: #eef7fa; font: 13px/1.4 system-ui, sans-serif; }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="hint">Drag to orbit. Keys: 1 full, 2 underwater layer only, 3 surface layer only.</div>
<!-- Import map goes here: "three" and "three/addons/" must resolve to Three.js release 0.160 (build/three.module.js and examples/jsm/). -->
<script type="module">
// Minimal, complete demonstration of the two-layer flat-plane sea.
// Everything the water shows is computed in WATER_FRAG; the plane itself never moves.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---- one wave table, used by BOTH the shader and JS (floating objects) ---- */
// [wavelength m, amplitude m, heading rad]
const WAVE_DEFS = [[9, 0.05, 1.3], [5.3, 0.03, 0.9], [3.1, 0.018, 1.9], [1.9, 0.011, 0.4],
  [1.1, 0.008, 2.5], [0.7, 0.005, -0.2], [0.45, 0.0035, 3.6], [0.3, 0.0025, 1.1]];
const WAVES = Array.from(WAVE_DEFS, ([lambda, amp, th], i) => {
  const k = 2 * Math.PI / lambda;
  return { dirX: Math.cos(th), dirZ: Math.sin(th), k, amp, rate: Math.sqrt(9.81 * k), phase: i * 1.7 };
});
const NW = WAVES.length;
function waveAt(x, z, t, kMax = Infinity) {           // same sum as waveField() below
  let h = 0, sx = 0, sz = 0;
  for (const w of WAVES) {
    if (w.k > kMax) continue;                          // big objects ignore ripples shorter than themselves
    const arg = (w.dirX * x + w.dirZ * z) * w.k - w.rate * t + w.phase;
    h += w.amp * Math.sin(arg);
    const c = w.amp * w.k * Math.cos(arg);
    sx += c * w.dirX; sz += c * w.dirZ;
  }
  return { h, slopeX: sx, slopeZ: sz };
}

/* ---- the underwater world is analytic: this box exists as a mesh above water AND as numbers below ---- */
const PIER = { midX: 4, midZ: -2, halfX: 1.2, halfZ: 3 };

const GL_NOISE = `
float hash12(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7)))*43758.5453123); }
float vnoise(vec2 p){
  vec2 i = floor(p), f = fract(p); f = f*f*(3.0 - 2.0*f);
  return mix(mix(hash12(i), hash12(i + vec2(1, 0)), f.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), f.x), f.y);
}`;

const WATER_FRAG = `
#define NW ` + NW + `
#include <packing>
varying vec3 vWorld;
uniform float uTime, uMode, uHasShadow;
uniform vec4 uWave[NW];          // dir.x, dir.z, k, amplitude
uniform vec2 uWaveP[NW];         // omega, phase
uniform vec4 uPier;              // cx, cz, half x, half z
uniform vec3 uSunDir, uSunRefr, uSunColor, uAmbient, uHorizon, uZenith;
uniform sampler2D uReflTex, uShadowMap;
uniform mat4 uReflMatrix, uShadowMatrix;
uniform vec2 uShadowTexel;
` + GL_NOISE + `

// Height + slope. 'px' is the world-space footprint of one pixel: waves too small to resolve
// are faded out (no aliasing) and their slope variance is returned so it can become roughness.
vec3 waveField(vec2 p, float px, out float lostVar){
  vec3 r = vec3(0.0); lostVar = 0.0;
  for(int i = 0; i < NW; i++){
    vec4 w = uWave[i];
    float fade = 1.0 - smoothstep(0.8, 2.6, px*w.z);
    float ph = dot(w.xy, p)*w.z - uWaveP[i].x*uTime + uWaveP[i].y;
    float sl = w.w*w.z;
    lostVar += 0.5*sl*sl*(1.0 - fade*fade);
    r.x += w.w*fade*sin(ph);
    r.yz += sl*fade*cos(ph)*w.xy;
  }
  return r;
}
// Trace and determinant of the height Hessian: needed for caustics.
vec2 waveHess(vec2 p, float px){
  float hxx = 0.0, hzz = 0.0, hxz = 0.0;
  for(int i = 0; i < NW; i++){
    vec4 w = uWave[i];
    float fade = 1.0 - smoothstep(0.8, 2.6, px*w.z);
    float s = -w.w*fade*w.z*w.z*sin(dot(w.xy, p)*w.z - uWaveP[i].x*uTime + uWaveP[i].y);
    hxx += s*w.x*w.x; hzz += s*w.y*w.y; hxz += s*w.x*w.y;
  }
  return vec2(hxx + hzz, hxx*hzz - hxz*hxz);
}

// Analytic seabed: shallow near the origin, deep far away. Always negative.
float floorH(vec2 p){
  float h = -1.4 - 7.0*smoothstep(12.0, 60.0, length(p));
  h += 0.3*(vnoise(p*0.15) - 0.5);
  return min(h, -0.02);
}
vec3 floorColor(vec2 p){
  vec3 sand = mix(vec3(0.74, 0.65, 0.48), vec3(0.90, 0.84, 0.68), vnoise(p*1.6));
  sand *= 0.94 + 0.06*sin(dot(p, vec2(0.83, 0.56))*15.0 + 5.0*vnoise(p*0.55));
  vec2 t = p/0.5;                                        // a tiled patch, so refraction is easy to judge
  float inPatch = step(max(abs(p.x), abs(p.y - 2.0)), 3.0);
  vec2 f = fract(t);
  float grout = smoothstep(0.0, 0.06, min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y)));
  vec3 tile = mix(vec3(0.05, 0.16, 0.48), vec3(0.90, 0.87, 0.76), mod(floor(t.x) + floor(t.y), 2.0));
  return mix(sand, mix(vec3(0.45), tile, grout), inPatch);
}
// Underwater continuation of the pier: 2D slab test in xz. Returns hit distance, 1e9 if missed.
float tracePier(vec3 P, vec3 rd, out vec3 n){
  n = vec3(0.0, 1.0, 0.0);
  vec2 d = vec2(abs(rd.x) < 1e-5 ? 1e-5 : rd.x, abs(rd.z) < 1e-5 ? 1e-5 : rd.z);
  vec2 ro = P.xz - uPier.xy;
  vec2 half2 = vec2(uPier.z, uPier.w);
  vec2 t1 = (-half2 - ro)/d, t2 = (half2 - ro)/d;
  vec2 tmn = min(t1, t2), tmx = max(t1, t2);
  float tN = max(tmn.x, tmn.y), tF = min(tmx.x, tmx.y);
  if(tF < 0.0 || tN > tF || tN < 0.0) return 1e9;
  n = tmn.x > tmn.y ? vec3(-sign(rd.x), 0.0, 0.0) : vec3(0.0, 0.0, -sign(rd.z));
  return tN;
}
// The scene's real directional shadow map, read by hand (three r160 packs depth into RGBA).
float shadowAt(vec3 wp){
  if(uHasShadow < 0.5) return 1.0;
  vec4 sc = uShadowMatrix*vec4(wp, 1.0); sc /= sc.w;
  if(sc.x < 0.0 || sc.x > 1.0 || sc.y < 0.0 || sc.y > 1.0 || sc.z > 1.0) return 1.0;
  float s = 0.0;
  for(int i = 0; i < 4; i++){
    vec2 o = (vec2(float(i & 1), float(i >> 1)) - 0.5)*1.6*uShadowTexel;
    s += step(sc.z - 0.0002, unpackRGBAToDepth(texture2D(uShadowMap, sc.xy + o)));
  }
  return s*0.25;
}

void main(){
  vec3 P = vWorld;
  vec3 toCam = cameraPosition - P;
  float dist = length(toCam);
  vec3 V = toCam/dist;
  float px = max(length(dFdx(P.xz)), length(dFdy(P.xz)));

  float lostVar;
  vec3 wf = waveField(P.xz, px, lostVar);
  vec3 nrm = normalize(vec3(-wf.y, 1.0, -wf.z));
  float sig2 = lostVar + 0.0004, sig = sqrt(sig2);
  float ndv = max(dot(nrm, V), 0.03);
  // Fresnel averaged over unresolved roughness: far water must not become a perfect mirror.
  float fres = 0.02 + 0.98*pow(1.0 - ndv, 5.0*exp(-2.69*sig))/(1.0 + 22.7*pow(sig, 1.5));

  /* ---------- layer 1: underwater ---------- */
  vec3 rd = refract(-V, nrm, 0.7502);
  if(rd.y > -0.08){ rd.y = -0.08; rd = normalize(rd); }
  float t = 2.0/(-rd.y);
  for(int i = 0; i < 4; i++) t = mix(t, floorH(P.xz + rd.xz*t)/rd.y, 0.85);   // fixed point on a smooth floor
  vec3 pn; float tp = tracePier(P, rd, pn);
  bool wall = tp < t; if(wall) t = tp;
  vec3 hit = P + rd*t;
  float depth = max(-hit.y, 0.0);
  vec2 xs = hit.xz + uSunRefr.xz*(depth/uSunRefr.y);     // where this light entered the water
  float shade = shadowAt(vec3(xs.x, 0.0, xs.y) - uSunDir*0.08);
  vec2 H = waveHess(xs, px);
  vec3 a = min(depth, 5.0)*vec3(0.235, 0.25, 0.265);     // per-channel focal distance: slight colour fringe
  vec3 caus = min(1.18/(abs(1.0 - a*H.x + a*a*H.y) + 0.18), vec3(4.5));
  vec3 albedo, fn;
  if(wall){ albedo = vec3(0.62, 0.58, 0.50)*(0.8 + 0.3*vnoise(vec2(hit.x + hit.z, hit.y)*3.0)); fn = pn; caus = mix(vec3(1.0), caus, 0.6); }
  else { albedo = floorColor(hit.xz); fn = vec3(0.0, 1.0, 0.0); }
  vec3 absorb = vec3(0.36, 0.062, 0.034);                // per metre: red dies first, so depth reads as blue
  vec3 light = uSunColor*max(dot(fn, uSunRefr), 0.0)*shade*caus*exp(-absorb*depth/uSunRefr.y) + uAmbient*exp(-absorb*depth);
  vec3 scat = vec3(0.008, 0.085, 0.20)*(uSunColor*0.6 + uAmbient);
  vec3 under = albedo*light*exp(-absorb*t) + scat*(1.0 - exp(-0.075*t));

  /* ---------- layer 2: mirror surface ---------- */
  vec4 rc = uReflMatrix*vec4(P, 1.0);
  vec3 nv = (viewMatrix*vec4(nrm.x, 0.0, nrm.z, 0.0)).xyz;
  vec2 ruv = rc.xy/rc.w + vec2(nv.x*0.045, nv.z*0.10);
  vec3 refl = texture2D(uReflTex, clamp(ruv, 0.002, 0.998), clamp((sig - 0.02)*40.0, 0.0, 4.0)).rgb;
  vec2 vh = V.xz/max(length(V.xz), 1e-4);
  vec3 Rr = reflect(-V, normalize(nrm + vec3(vh.x, 0.0, vh.y)*sig*1.3));
  refl = mix(refl, mix(uHorizon, uZenith, pow(max(Rr.y, 0.0), 0.5)), smoothstep(0.035, 0.10, sig));
  // Sun glint: Gaussian of (slope needed to mirror the sun - slope the wave has here).
  vec3 Hh = normalize(V + uSunDir);
  float Hy = max(Hh.y, 0.05);
  vec2 dS = -Hh.xz/Hy - wf.yz;
  float sg2 = sig2 + 0.0006;
  float D = exp(-dot(dS, dS)/(2.0*sg2))/(6.2832*sg2);
  float Fh = 0.02 + 0.98*pow(1.0 - max(dot(V, Hh), 0.0), 5.0);
  vec3 spec = uSunColor*min(0.8*Fh*D/(4.0*max(V.y, 0.08)*Hy*Hy*Hy*Hy), 12.0)*shadowAt(P - uSunDir*0.08);

  vec3 col = mix(under, refl, fres) + spec;
  if(uMode > 0.5 && uMode < 1.5) col = under;
  if(uMode > 1.5) col = refl*fres + spec;
  col = mix(col, uHorizon, 1.0 - exp(-dist*dist*1.2e-6));
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/* ---------------- setup ---------------- */
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.autoUpdate = false;                   // two scene passes per frame: update shadows once
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, 1, 0.3, 6000);
camera.position.set(-7, 3.2, 12);
const controls = new OrbitControls(camera, canvas);
const { target } = controls;
target.set(1, 0.5, 0);
controls.maxPolarAngle = 1.5;                            // keep the camera above the water

const sunDir = new THREE.Vector3(0.45, 0.5, -0.74).normalize();
const eta = 1 / 1.333, kk = eta * sunDir.y - Math.sqrt(1 - eta * eta * (1 - sunDir.y * sunDir.y));
const sunI = 3.3, hemiI = 1.2;
const U = {
  uTime: { value: 0 }, uMode: { value: 0 }, uHasShadow: { value: 0 },
  uWave: { value: Array.from(WAVES, w => new THREE.Vector4(w.dirX, w.dirZ, w.k, w.amp)) },
  uWaveP: { value: Array.from(WAVES, w => new THREE.Vector2(w.rate, w.phase)) },
  uPier: { value: new THREE.Vector4(PIER.midX, PIER.midZ, PIER.halfX, PIER.halfZ) },
  uSunDir: { value: sunDir },
  uSunRefr: { value: new THREE.Vector3(eta * sunDir.x, eta * sunDir.y - kk, eta * sunDir.z).normalize() },
  uSunColor: { value: new THREE.Vector3(1, 0.95, 0.86).multiplyScalar(sunI / Math.PI) },   // radiance of a white lit surface
  uAmbient: { value: new THREE.Vector3(0.55, 0.9, 1.5).multiplyScalar(hemiI / Math.PI) },
  uHorizon: { value: new THREE.Vector3(0.46, 0.67, 0.92) },
  uZenith: { value: new THREE.Vector3(0.02, 0.11, 0.46) },
  uReflTex: { value: null }, uReflMatrix: { value: new THREE.Matrix4() },
  uShadowMap: { value: null }, uShadowMatrix: { value: new THREE.Matrix4() }, uShadowTexel: { value: new THREE.Vector2(1 / 2048, 1 / 2048) },
};

scene.add(new THREE.HemisphereLight(new THREE.Color(0.55, 0.9, 1.5), 0x8a8068, hemiI));
const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.95, 0.86), sunI);
sun.position.copy(sunDir).multiplyScalar(60);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow, { camera: new THREE.OrthographicCamera(-20, 20, 20, -20, 10, 120) });
scene.add(sun);

// sky dome drawn at the far plane; the same two colours feed the water's far-field reflection
const sky = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, uniforms: U,
  vertexShader: `varying vec3 vDir; void main(){ vDir = position; vec4 eye = viewMatrix*vec4(position, 0.0);
    gl_Position = projectionMatrix*vec4(vec3(eye), 1.0); gl_Position.z = gl_Position.w; }`,
  fragmentShader: `varying vec3 vDir; uniform vec3 uSunDir, uSunColor, uHorizon, uZenith;
    void main(){ vec3 d = normalize(vDir); float mu = max(dot(d, uSunDir), 0.0);
      vec3 c = mix(uHorizon, uZenith, pow(max(d.y, 0.0), 0.5)) + uSunColor*(0.25*pow(mu, 60.0) + 25.0*smoothstep(0.99994, 0.99997, mu));
      gl_FragColor = vec4(c, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
}));
sky.frustumCulled = false; sky.renderOrder = -10;
scene.add(sky);

// the pier mesh: starts below the waterline; the shader draws its underwater part
const stone = new THREE.MeshStandardMaterial({ color: 0xcfc0a0, roughness: 0.95 });
const pier = new THREE.Mesh(new THREE.BoxGeometry(PIER.halfX * 2, 1.8, PIER.halfZ * 2), stone);
pier.position.set(PIER.midX, 0.4, PIER.midZ);
pier.castShadow = pier.receiveShadow = true;
scene.add(pier);

// a floating crate that rides the same wave sum the shader draws
const crate = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.7, 0.7), new THREE.MeshStandardMaterial({ color: 0x9a6a36, roughness: 0.8 }));
crate.castShadow = true;
scene.add(crate);

// the sea: one flat plane. Subdivide it so interpolated world positions stay precise.
const waterGeo = new THREE.PlaneGeometry(8000, 8000, 80, 80);
waterGeo.rotateX(-Math.PI / 2);
const water = new THREE.Mesh(waterGeo, new THREE.ShaderMaterial({
  uniforms: U, fragmentShader: WATER_FRAG,
  vertexShader: `varying vec3 vWorld; void main(){ vec4 w = modelMatrix*vec4(position, 1.0); vWorld = vec3(w); gl_Position = projectionMatrix*viewMatrix*w; }`,
}));
water.frustumCulled = false;
scene.add(water);

/* ---- planar reflection: mirrored camera, clip plane at the surface, mipmaps for rough far water ---- */
const reflRT = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
U.uReflTex.value = reflRT.texture;
const mirror = new THREE.PerspectiveCamera();
const clipOn = [new THREE.Plane(new THREE.Vector3(0, 1, 0), 0.02)], clipOff = [];
const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
const f = new THREE.Vector3(), up = new THREE.Vector3(), tgt = new THREE.Vector3();
function updateMirror() {
  camera.updateMatrixWorld();
  mirror.position.set(camera.position.x, -camera.position.y, camera.position.z);
  f.set(0, 0, -1).applyQuaternion(camera.quaternion); f.y *= -1;
  up.set(0, 1, 0).applyQuaternion(camera.quaternion); up.y *= -1;
  mirror.up.copy(up);
  mirror.lookAt(tgt.copy(mirror.position).add(f));
  mirror.projectionMatrix.copy(camera.projectionMatrix);
  mirror.projectionMatrixInverse.copy(camera.projectionMatrixInverse);
  mirror.updateMatrixWorld();
  U.uReflMatrix.value.copy(bias).multiply(mirror.projectionMatrix).multiply(mirror.matrixWorldInverse);
}

function resize() {
  const w = innerWidth, h = innerHeight, pr = Math.min(devicePixelRatio || 1, 1.5);
  renderer.setPixelRatio(pr); renderer.setSize(w, h, false);
  reflRT.setSize(Math.floor(w * pr / 2), Math.floor(h * pr / 2));
  camera.aspect = w / h; camera.updateProjectionMatrix();
}
addEventListener('resize', resize); resize();
addEventListener('keydown', e => { if ('123'.includes(e.key)) U.uMode.value = +e.key - 1; });

const UP = new THREE.Vector3(0, 1, 0), n = new THREE.Vector3();
let time = 0;
function tick(dt) {
  time += dt; U.uTime.value = time;
  controls.update();
  const w = waveAt(-1.5, 3, time, 9);
  crate.position.set(-1.5, 0.1 + w.h, 3);
  crate.quaternion.setFromUnitVectors(UP, n.set(-w.slopeX, 1, -w.slopeZ).normalize());

  renderer.shadowMap.needsUpdate = true;
  updateMirror();
  water.visible = false;
  renderer.clippingPlanes = clipOn;
  renderer.setRenderTarget(reflRT); renderer.clear(); renderer.render(scene, mirror);
  renderer.setRenderTarget(null);
  renderer.clippingPlanes = clipOff;
  water.visible = true;
  const { map: depthMap, matrix: depthMatrix } = sun.shadow;
  if (depthMap) { U.uShadowMap.value = depthMap.texture; U.uShadowMatrix.value.copy(depthMatrix); U.uHasShadow.value = 1; }
  renderer.render(scene, camera);
}
const clock = new THREE.Clock();
(function loop() { requestAnimationFrame(loop); tick(Math.min(clock.getDelta(), 0.05)); })();
globalThis.__demo = { tick, camera, controls, U };          // lets a test harness render frames while the tab is hidden
</script>
</body>
</html>
```
