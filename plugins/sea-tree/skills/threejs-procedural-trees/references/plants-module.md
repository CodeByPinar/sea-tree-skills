# Plant module

The complete plant module (Three.js r160, ES module). Save the code block below as `plants.js`, unchanged, and import `createPlantKit` from it. Copy the block out with a tool rather than retyping it: it is long, and the species tables are easy to damage.

The block declares `createPlantKit` as a plain function. When you save it as a module file, put the module keyword that makes a function importable in front of `function createPlantKit`.

It imports `three` as a bare module name, so the page that uses it needs an import map or a bundler that resolves `three`.

```js
// plants.js: procedural trees and plants for Three.js (tested with r160). No textures, no models.
//
//   Import createPlantKit from this file, then:
//   const kit = createPlantKit({ scene, sunDir, sunColor });   // sunColor: light colour * intensity / PI
//   kit.plant('olive', x, z);                                   // returns a THREE.Object3D
//   kit.update(dt);                                             // every frame: advances the wind
//
// Species: olive, oak, birch, willow, stonePine, spruce, cypress, datePalm,
//          boxwood, lavender, bougainvillea, agave, fern, grass, flowers.
import * as THREE from 'three';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const C = hex => new THREE.Color(hex);
const sstep = THREE.MathUtils.smoothstep;
const dot3 = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;

function createPlantKit({ scene, sunDir, sunColor, quality = 1, seed = 20260101, wind = 1 }) {
  const Q = quality;
  // Seeded random numbers (the mulberry32 sequence), so a scene is the same on every load.
  // Integer steps go through typed arrays and arithmetic: wrap32 keeps a sum in 32 bits, shiftRight
  // is an unsigned shift, bitOr is a bitwise or written with xor.
  const i32 = new Int32Array(1), u32 = new Uint32Array(1);
  const wrap32 = x => { i32[0] = x; return i32[0]; };
  const shiftRight = (x, n) => { u32[0] = x; return Math.floor(u32[0] / 2 ** n); };
  const bitOr = (a, b) => (a + b + (a ^ b)) / 2;
  let s0 = seed;
  const rnd = () => {
    s0 = wrap32(s0 + 27947 * 65536 + 31221);
    let t = Math.imul(s0 ^ shiftRight(s0, 15), bitOr(1, s0));
    t = (t + Math.imul(t ^ shiftRight(t, 7), bitOr(61, t))) ^ t;
    return shiftRight(t ^ shiftRight(t, 14), 0) / 2 ** 32;
  };
  const randUnit = () => { const u = rnd() * 2 - 1, a = rnd() * 6.283, r = Math.sqrt(1 - u * u); return v3(r * Math.cos(a), u, r * Math.sin(a)); };
  const U = { uTime: { value: 0 }, uWind: { value: wind }, uSunDir: { value: sunDir }, uSunColor: { value: sunColor } };

  /* ================= geometry primitives ================= */
  class Geo {
    constructor() { this.p = []; this.c = []; this.i = []; }
    v(q, col) { this.p.push(q.x, q.y, q.z); this.c.push(col.r, col.g, col.b); return this.p.length / 3 - 1; }
    quad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
    toGeometry() {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
      g.setIndex(this.i); g.computeVertexNormals();
      return g;
    }
  }
  // A leaf: one quad folded along the midrib. o base, a axis, s side direction.
  function leaf(G, o, a, s, len, wid, fold, c0, c1) {
    const n = v3().crossVectors(s, a).normalize();
    const mid = o.clone().addScaledVector(a, len * 0.42).addScaledVector(n, fold), cm = c0.clone().lerp(c1, 0.6);
    G.quad(G.v(o, c0), G.v(mid.clone().addScaledVector(s, wid / 2), cm), G.v(o.clone().addScaledVector(a, len), c1), G.v(mid.clone().addScaledVector(s, -wid / 2), cm));
  }
  // A long blade or rachis: a strip through points, V-folded, with a width per point.
  function blade(G, pts, wids, s, n, fold, c0, c1) {
    const row = [];
    for (let i = 0; i < pts.length; i++) {
      const col = c0.clone().lerp(c1, i / (pts.length - 1)), w = wids[i];
      row.push([G.v(pts[i].clone().addScaledVector(s, w / 2).addScaledVector(n, fold * w), col), G.v(pts[i], col), G.v(pts[i].clone().addScaledVector(s, -w / 2).addScaledVector(n, fold * w), col)]);
    }
    for (let i = 0; i < pts.length - 1; i++) { G.quad(row[i][0], row[i][1], row[i + 1][1], row[i + 1][0]); G.quad(row[i][1], row[i][2], row[i + 1][2], row[i + 1][1]); }
  }
  function twig(G, len, w, col) {
    for (const [dx, dz] of [[w, 0], [0, w]]) G.quad(G.v(v3(-dx, 0, -dz), col), G.v(v3(dx, 0, dz), col), G.v(v3(dx * 0.4, len, dz * 0.4), col), G.v(v3(-dx * 0.4, len, -dz * 0.4), col));
  }

  /* ================= sprigs: the instanced unit. Unit length along +Y. ================= */
  const SPRIG = {
    olive: () => {                                      // opposite pairs, each pair turned 90 degrees
      const G = new Geo(), c0 = C(0x74875a), c1 = C(0xa3b388);
      twig(G, 1, 0.014, C(0x6a5a44));
      for (let k = 0; k < 7; k++) {
        const y = 0.1 + 0.85 * k / 6, rot = k * 1.57 + 0.4;
        for (const sg of [1, -1]) { const ox = Math.cos(rot) * sg, oz = Math.sin(rot) * sg; leaf(G, v3(0, y, 0), v3(ox * 0.78, 0.62, oz * 0.78).normalize(), v3(-oz, 0, ox), 0.31 - 0.08 * k / 7, 0.064, 0.014, c0, c1); }
      }
      return G.toGeometry();
    },
    broad: (a = 0x2f5a2a, b = 0x4f8a3a) => () => {       // alternate ovate leaves: oak, citrus, laurel
      const G = new Geo(), c0 = C(a), c1 = C(b);
      twig(G, 1, 0.016, C(0x4a4030));
      for (let k = 0; k < 7; k++) { const rot = k * 2.4, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(0, 0.1 + 0.14 * k, 0), v3(ox * 0.8, 0.6, oz * 0.8).normalize(), v3(-oz, 0, ox), 0.42, 0.22, 0.03, c0, c1); }
      return G.toGeometry();
    },
    small: () => {                                      // birch, poplar: small pointed leaves on thin stalks
      const G = new Geo(), c0 = C(0x5c8a2e), c1 = C(0x9bbf45);
      twig(G, 1, 0.008, C(0x3d2f25));
      for (let k = 0; k < 10; k++) { const rot = k * 2.4, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(ox * 0.05, 0.08 + 0.095 * k, oz * 0.05), v3(ox * 0.75, -0.25, oz * 0.75).normalize(), v3(-oz, 0, ox), 0.2, 0.15, 0.02, c0, c1); }
      return G.toGeometry();
    },
    cypress: () => {                                    // flat fan of scale-leaf branchlets
      const G = new Geo(), c0 = C(0x263d22), c1 = C(0x55733b);
      twig(G, 1, 0.012, C(0x3a3324));
      for (let k = 0; k < 6; k++) {
        const y = 0.06 + 0.8 * k / 5, len = 0.5 * (1 - 0.6 * k / 5);
        for (const sg of [1, -1]) { const a = v3(sg * 0.72, 0.68, (k % 2 ? 0.14 : -0.14) * sg).normalize(); leaf(G, v3(0, y, 0), a, v3(-a.y * sg, a.x * sg, 0).normalize(), len, 0.10, 0.012, c0, c1); }
      }
      return G.toGeometry();
    },
    pine: () => {                                       // a tuft of long needles around the twig tip
      const G = new Geo(), c0 = C(0x2f4a22), c1 = C(0x6a8a3a);
      twig(G, 0.7, 0.016, C(0x5a4632));
      for (let k = 0; k < 34; k++) {
        const rot = k * 2.4, el = 0.35 + 0.75 * ((k * 7) % 10) / 10, ox = Math.cos(rot), oz = Math.sin(rot);
        leaf(G, v3(0, 0.3 + 0.4 * (k / 34), 0), v3(ox * Math.sin(el), Math.cos(el), oz * Math.sin(el)), v3(-oz, 0, ox), 0.7, 0.03, 0.004, c0, c1);
      }
      return G.toGeometry();
    },
    spruce: () => {                                     // a comb of short needles on a twig
      const G = new Geo(), c0 = C(0x1f3b26), c1 = C(0x4a6e45);
      twig(G, 1, 0.014, C(0x4a3a2a));
      for (let k = 0; k < 20; k++) {
        const y = 0.04 + 0.048 * k;
        for (const [ox, oz] of [[1, 0.25], [-1, 0.25], [0.45, 1], [-0.45, 1]]) leaf(G, v3(0, y, 0), v3(ox * 0.8, 0.45, oz * 0.8).normalize(), v3(-oz, 0, ox).normalize(), 0.22, 0.034, 0.004, c0, c1);
      }
      return G.toGeometry();
    },
    willow: () => {                                     // a hanging strand of narrow leaves
      const G = new Geo(), c0 = C(0x5e8231), c1 = C(0xa6bf55);
      twig(G, 1, 0.006, C(0x8a8a3a));
      for (let k = 0; k < 14; k++) { const rot = k * 2.4, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(0, 0.05 + 0.068 * k, 0), v3(ox * 0.5, 0.86, oz * 0.5).normalize(), v3(-oz, 0, ox), 0.2, 0.032, 0.006, c0, c1); }
      return G.toGeometry();
    },
    frond: () => {                                      // palm frond: arching rachis, leaflets both sides
      const G = new Geo(), c0 = C(0x3a5a26), c1 = C(0x7a9a42), arch = 0.42, pts = [], wid = [];
      for (let i = 0; i <= 8; i++) { const y = i / 8; pts.push(v3(0, y, -arch * y * y)); wid.push(0.035 * (1 - 0.7 * y)); }
      blade(G, pts, wid, v3(1, 0, 0), v3(0, 0, 1), 0.3, C(0x6a7a3a), C(0x8a9a4a));
      for (let k = 0; k < 26; k++) {
        const y = 0.14 + 0.84 * k / 25, len = 0.30 * Math.pow(Math.sin(Math.PI * Math.pow(y, 0.8)), 0.6) + 0.04;
        for (const sg of [1, -1]) leaf(G, v3(0, y, -arch * y * y), v3(sg * 0.82, 0.42, -0.28 - arch * y).normalize(), v3(0.42 * sg, -0.82, 0).normalize(), len, 0.045, 0.008, c0, c1);
      }
      return G.toGeometry();
    },
    fern: () => {                                       // fern frond: tapering pinnae on an arched stem
      const G = new Geo(), c0 = C(0x2f6a2a), c1 = C(0x7ab04a), arch = 0.55;
      for (let k = 0; k < 18; k++) {
        const y = 0.12 + 0.86 * k / 17, len = 0.26 * (1 - 0.8 * Math.pow(y, 1.6)) + 0.02;
        for (const sg of [1, -1]) leaf(G, v3(0, y, -arch * y * y), v3(sg * 0.9, 0.3, -0.15 - arch * y).normalize(), v3(0.3 * sg, -0.9, 0).normalize(), len, 0.06, 0.006, c0, c1);
      }
      const pts = [], wid = [];
      for (let i = 0; i <= 6; i++) { const y = i / 6; pts.push(v3(0, y, -arch * y * y)); wid.push(0.016); }
      blade(G, pts, wid, v3(1, 0, 0), v3(0, 0, 1), 0.2, C(0x4a5a2a), C(0x6a8a3a));
      return G.toGeometry();
    },
    grass: (a = 0x3d5a24, b = 0xa9a85a) => () => {       // a fan of arching blades
      const G = new Geo(), c0 = C(a), c1 = C(b);
      for (let k = 0; k < 11; k++) {
        const rot = k * 2.4, lean = 0.15 + 0.5 * ((k * 7) % 5) / 5, ox = Math.cos(rot), oz = Math.sin(rot), L = 0.6 + 0.4 * ((k * 3) % 4) / 4, pts = [], wid = [];
        for (let i = 0; i <= 4; i++) { const t = i / 4; pts.push(v3(ox * (0.03 + lean * t * t * L), L * t * (1 - 0.25 * t * lean), oz * (0.03 + lean * t * t * L))); wid.push(0.05 * (1 - 0.9 * t)); }
        blade(G, pts, wid, v3(-oz, 0, ox), v3(ox, 0.3, oz).normalize(), 0.25, c0, c1);
      }
      return G.toGeometry();
    },
    agave: () => {                                      // one thick, tapering, gutter-shaped blade
      const G = new Geo(), pts = [], wid = [];
      for (let i = 0; i <= 6; i++) { const t = i / 6; pts.push(v3(0, t, -0.18 * t * t)); wid.push(0.24 * Math.pow(Math.sin(Math.PI * (0.18 + 0.82 * t)), 0.7) * (1 - 0.35 * t) + 0.004); }
      blade(G, pts, wid, v3(1, 0, 0), v3(0, 0, 1), 0.38, C(0x5f8a7a), C(0x9fbfa8));
      return G.toGeometry();
    },
    lavender: () => {                                   // grey leaves low on the stem, a purple spike on top
      const G = new Geo(), g0 = C(0x6f8a6a), g1 = C(0xa5b79a), p0 = C(0x5a3f9a), p1 = C(0x9a7ad0);
      twig(G, 1, 0.008, C(0x7a8a6a));
      for (let k = 0; k < 8; k++) { const rot = k * 2.4, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(0, 0.04 + 0.05 * k, 0), v3(ox * 0.6, 0.8, oz * 0.6).normalize(), v3(-oz, 0, ox), 0.22, 0.03, 0.005, g0, g1); }
      for (let k = 0; k < 26; k++) { const rot = k * 2.4, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(ox * 0.01, 0.66 + 0.013 * k, oz * 0.01), v3(ox * 0.8, 0.6, oz * 0.8).normalize(), v3(-oz, 0, ox), 0.07, 0.045, 0.01, p0, p1); }
      return G.toGeometry();
    },
    bract: () => {                                      // bougainvillea: papery bracts in threes
      const G = new Geo(), c0 = C(0xa3155f), c1 = C(0xe2459b);
      twig(G, 1, 0.012, C(0x4a4030));
      [[0.45, 0.2], [0.75, 2.3], [1.0, 4.1]].forEach(([y, r0]) => { for (let k = 0; k < 3; k++) { const rot = r0 + k * 2.094, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(ox * 0.02, y, oz * 0.02), v3(ox * 0.85, 0.5, oz * 0.85).normalize(), v3(-oz, 0, ox), 0.30, 0.24, 0.035, c0, c1); } });
      return G.toGeometry();
    },
    flower: (petal0, petal1, n, cup, centre) => () => {  // a stem, two leaves, a ring of petals
      const G = new Geo(), c0 = C(petal0), c1 = C(petal1), g0 = C(0x3d6a2a), g1 = C(0x6a9a3a), mid = C(centre);
      twig(G, 1, 0.01, g0);
      for (const sg of [1, -1]) leaf(G, v3(0, 0.25, 0), v3(sg * 0.7, 0.7, 0.1).normalize(), v3(0, 0, 1), 0.3, 0.07, 0.01, g0, g1);
      for (let k = 0; k < n; k++) { const rot = k * 6.283 / n, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(ox * 0.02, 1, oz * 0.02), v3(ox * Math.cos(cup), Math.sin(cup), oz * Math.cos(cup)), v3(-oz, 0, ox), 0.2, n > 6 ? 0.06 : 0.2, 0.012, c0, c1); }
      for (let k = 0; k < 6; k++) { const rot = k * 1.047, ox = Math.cos(rot), oz = Math.sin(rot); leaf(G, v3(0, 1.005, 0), v3(ox * 0.9, 0.4, oz * 0.9).normalize(), v3(-oz, 0, ox), 0.045, 0.05, 0.01, mid, mid); }
      return G.toGeometry();
    },
  };
  const geoCache = new Map();
  const sprig = (key, maker) => { if (!geoCache.has(key)) geoCache.set(key, maker()); return geoCache.get(key); };

  /* ================= wind ================= */
  // The same displacement must run in the colour pass AND in the shadow pass, for leaves AND for wood.
  // Otherwise leaves slide off their branches and shadows stand still under a moving tree.
  // Whole-plant bend: grows with height squared, phase from the plant's position. k = bend / height^2.
  const WIND_GUST = `
float windGust(vec3 treePos, float y){ return 0.6*sin(uTime*0.8 + treePos.x*0.31 + treePos.z*0.17) + 0.4*sin(uTime*1.9 + treePos.x*0.7 + y*0.25); }
vec2 windBend(vec3 treePos, float y, float k){ float h = max(y, 0.0); return vec2(0.8, 0.6)*windGust(treePos, y)*k*h*h*uWind; }`;
  const WIND_FOLIAGE = `
vec4 mvPosition = vec4(transformed, 1.0);
#ifdef USE_INSTANCING
  mvPosition = instanceMatrix * mvPosition;
#endif
{
  float fl = sin(uTime*5.3 + aCrown.w + mvPosition.y*2.0)*uSway.y*uWind*clamp(position.y, 0.0, 1.0);   // flutter at the sprig's tip
  mvPosition.xz += windBend(vec3(modelMatrix[3]), mvPosition.y, uSway.x/(uSway.z*uSway.z)) + aCrown.xz*fl;
  mvPosition.y += fl*0.6;
}
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;
`;
  const WIND_WOOD = `
transformed.xz += windBend(vec3(modelMatrix[3]), transformed.y, aBark.w);`;

  /* ================= foliage material ================= */
  const FOLIAGE_VERT_HEAD = `#include <common>
attribute vec4 aCrown;
uniform float uTime, uWind;
uniform vec3 uSway;` + WIND_GUST;
  function foliage(o) {
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: o.rough ?? 0.6 });
    const own = { uBack: { value: C(o.back ?? 0xffffff) }, uBackMix: { value: o.backMix ?? 0 }, uTrans: { value: o.trans ?? 0.3 }, uSway: { value: v3(o.bend ?? 0.02, o.flutter ?? 0.01, o.height ?? 5) } };
    m.onBeforeCompile = shader => {
      Object.assign(shader.uniforms, own, U);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', FOLIAGE_VERT_HEAD)
        .replace('#include <defaultnormal_vertex>', `#include <defaultnormal_vertex>
transformedNormal = normalize(mix(transformedNormal, normalMatrix*vec3(aCrown), 0.5));`)
        .replace('#include <project_vertex>', WIND_FOLIAGE);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>
uniform vec3 uBack, uSunDir, uSunColor;
uniform float uBackMix, uTrans;`)
        .replace('#include <color_fragment>', `#include <color_fragment>
if(!gl_FrontFacing) diffuseColor.rgb = mix(diffuseColor.rgb, uBack*dot(diffuseColor.rgb, vec3(1.15)), uBackMix);`)
        .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
normal = normalize(vNormal);`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
{
  vec3 Lv = normalize((viewMatrix*vec4(uSunDir, 0.0)).xyz);
  float back = pow(max(dot(-normalize(vViewPosition), Lv), 0.0), 3.0);
  totalEmissiveRadiance += diffuseColor.rgb*uSunColor*uTrans*(0.9*back + 0.35*max(dot(-normal, Lv), 0.0));
}`);
    };
    m.customProgramCacheKey = () => 'foliage';
    // shadow pass: a depth material with the same wind, so leaf shadows move with the leaves
    const dm = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
    dm.onBeforeCompile = shader => {
      Object.assign(shader.uniforms, own, U);
      shader.vertexShader = shader.vertexShader.replace('#include <common>', FOLIAGE_VERT_HEAD).replace('#include <project_vertex>', WIND_FOLIAGE);
    };
    dm.customProgramCacheKey = () => 'foliageDepth';
    m.userData.depth = dm;
    m.userData.bendK = (o.bend ?? 0.02) / ((o.height ?? 5) ** 2);
    return m;
  }
  const matCache = new Map();
  const fol = (key, o) => { if (!matCache.has(key)) matCache.set(key, foliage(o)); return matCache.get(key); };

  /* ================= bark material: procedural colour and relief, wrapped seamlessly around the branch ================= */
  // type 0 furrowed, 1 birch (white with dark scars), 2 plated (pine), 3 ringed (palm)
  function barkMat(o) {
    const m = new THREE.MeshStandardMaterial({ roughness: o.rough ?? 0.95 });
    const own = { uBarkA: { value: C(o.a) }, uBarkB: { value: C(o.b) }, uBark: { value: new THREE.Vector4(o.type ?? 0, o.fa ?? 9, o.fv ?? 1.2, o.bump ?? 0.02) } };
    m.onBeforeCompile = shader => {
      Object.assign(shader.uniforms, own, U);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>
attribute vec4 aBark;
varying vec3 vBark;
uniform float uTime, uWind;` + WIND_GUST)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
vBark = vec3(aBark);` + WIND_WOOD);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>
varying vec3 vBark;
uniform vec3 uBarkA, uBarkB;
uniform vec4 uBark;
float bh(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7)))*43758.5453123); }
float bn(vec3 p){
  vec3 i = floor(p), f = fract(p); f = f*f*(3.0 - 2.0*f);
  return mix(mix(mix(bh(i), bh(i + vec3(1, 0, 0)), f.x), mix(bh(i + vec3(0, 1, 0)), bh(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(bh(i + vec3(0, 0, 1)), bh(i + vec3(1, 0, 1)), f.x), mix(bh(i + vec3(0, 1, 1)), bh(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}`)
        // (angle, distance along, radius) -> a point on a cylinder, so the pattern has no seam around the branch
        .replace('#include <color_fragment>', `#include <color_fragment>
float bR = max(vBark.z, 0.03);
vec3 bq = vec3(cos(vBark.x)*bR, sin(vBark.x)*bR, vBark.y);
vec3 bs = vec3(uBark.y, uBark.y, uBark.z);
float bn1 = bn(bq*bs), bn2 = bn(bq*bs*2.3 + 7.1), bfine = bn(bq*38.0);
float bridge = 1.0 - abs(2.0*(0.65*bn1 + 0.35*bn2) - 1.0);
float barkH;
vec3 bcol;
if(uBark.x < 0.5){
  barkH = 1.0 - smoothstep(0.62, 0.95, bridge);
  bcol = mix(uBarkB, uBarkA, barkH);
} else if(uBark.x < 1.5){
  float scar = smoothstep(0.70, 0.78, bn(vec3(cos(vBark.x)*bR*5.0, sin(vBark.x)*bR*5.0, vBark.y*34.0)));
  scar = clamp(scar + 0.8*smoothstep(0.78, 0.9, bn(bq*vec3(3.0, 3.0, 1.2) + 3.0)), 0.0, 1.0);
  barkH = 1.0 - 0.6*scar;
  bcol = mix(uBarkA, uBarkB, scar);
} else if(uBark.x < 2.5){
  barkH = 1.0 - smoothstep(0.55, 0.90, bridge);
  bcol = mix(uBarkB, uBarkA, barkH*(0.6 + 0.4*bn2));
} else {
  barkH = smoothstep(0.0, 0.5, abs(fract(vBark.y*uBark.z + 0.15*bn1) - 0.5)*2.0);
  bcol = mix(uBarkB, uBarkA, barkH)*(0.85 + 0.3*bn2);
}
bcol *= 0.78 + 0.44*bfine;
bcol = mix(bcol, vec3(0.30, 0.36, 0.20), smoothstep(0.62, 0.85, bn(bq*2.1 + 3.0))*0.22);
diffuseColor.rgb = bcol;`)
        // relief from the same height: perturb the normal with screen-space derivatives
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{
  vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition);
  vec3 r1 = cross(dpy, normal), r2 = cross(normal, dpx);
  float det = dot(dpx, r1);
  normal = normalize(abs(det)*normal - uBark.w*sign(det)*(dFdx(barkH)*r1 + dFdy(barkH)*r2));
}`);
    };
    m.customProgramCacheKey = () => 'bark';
    return m;
  }
  const barkDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  barkDepth.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, U);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>
attribute vec4 aBark;
uniform float uTime, uWind;` + WIND_GUST)
      .replace('#include <begin_vertex>', '#include <begin_vertex>' + WIND_WOOD);
  };
  barkDepth.customProgramCacheKey = () => 'barkDepth';
  const BARK = {
    olive: barkMat({ type: 0, a: 0x8d7d69, b: 0x342c25, fa: 17, fv: 1.8, bump: 0.03 }),
    oak: barkMat({ type: 0, a: 0x6a5a4a, b: 0x2a231d, fa: 14, fv: 1.0, bump: 0.03 }),
    grey: barkMat({ type: 0, a: 0x7a7468, b: 0x3a3630, fa: 16, fv: 1.6, bump: 0.018 }),
    birch: barkMat({ type: 1, a: 0xe9e6dc, b: 0x2a2622, fa: 6, fv: 2, bump: 0.012, rough: 0.8 }),
    pine: barkMat({ type: 2, a: 0xa8683f, b: 0x3a2a20, fa: 7, fv: 2.6, bump: 0.035 }),
    palm: barkMat({ type: 3, a: 0x9a8468, b: 0x4a3c2c, fa: 5, fv: 7.5, bump: 0.03 }),
  };

  /* ================= instancing ================= */
  const _m = new THREE.Matrix4(), _x = v3(), _y = v3(), _z = v3(), _s = v3();
  // items: { p, axis (sprig direction), face (hint for the leaf plane), s (scale), col (tint), outward (normal pointing out of the crown), phase (wind phase) }
  function scatter(g, baseGeo, mat, items, shadow = true) {
    if (!items.length) return null;
    const geo = baseGeo.clone();                         // per-mesh clone: aCrown is an instanced attribute of the geometry
    const im = new THREE.InstancedMesh(geo, mat, items.length), cr = new Float32Array(items.length * 4);
    items.forEach((it, i) => {
      _y.copy(it.axis).normalize();
      _z.copy(it.face).addScaledVector(_y, -dot3(it.face, _y));
      if (_z.lengthSq() < 1e-5) _z.set(_y.y, _y.z, _y.x).addScaledVector(_y, -(_y.y * _y.x + _y.z * _y.y + _y.x * _y.z));
      _z.normalize(); _x.crossVectors(_y, _z);
      _m.makeBasis(_x, _y, _z).scale(_s.setScalar(it.s)).setPosition(it.p);
      im.setMatrixAt(i, _m); im.setColorAt(i, it.col);
      cr.set([it.outward.x, it.outward.y, it.outward.z, it.phase], i * 4);
    });
    geo.setAttribute('aCrown', new THREE.InstancedBufferAttribute(cr, 4));
    im.castShadow = shadow; im.receiveShadow = true;
    im.customDepthMaterial = mat.userData.depth;
    g.add(im);
    return im;
  }
  const tint = (ao, spread = 0.3) => new THREE.Color(ao * (1 - spread / 2 + spread * rnd()), ao * (1 - spread / 2 + spread * rnd()), ao * (1 - spread / 2 + spread * rnd()));

  /* ================= branches ================= */
  // Tapered tubes with parallel-transported frames, a closed tip, and (angle, distance, radius) for the bark shader.
  class Tubes {
    constructor() { this.p = []; this.b = []; this.i = []; }
    add(pts, radii, o = {}) {
      const sides = o.sides ?? 6, base = this.p.length / 3, T = v3(), N = v3(), B = v3(), pT = v3(), P = v3(), q = new THREE.Quaternion();
      const phase = rnd() * 6.28, vOff = rnd() * 20;
      let dist = 0;
      for (let j = 0; j < pts.length; j++) {
        if (j < pts.length - 1) T.subVectors(pts[j + 1], pts[j]).normalize();
        if (j === 0) { N.set(1, 0, 0); if (Math.abs(T.x) > 0.9) N.set(0, 0, 1); }
        else { q.setFromUnitVectors(pT, T); N.applyQuaternion(q); dist += pts[j].distanceTo(pts[j - 1]); }
        N.addScaledVector(T, -dot3(N, T)).normalize(); B.crossVectors(T, N);
        for (let k = 0; k < sides; k++) {
          const a = k / sides * Math.PI * 2 + (o.twist ?? 0) * dist;
          let r = radii[j];
          if (o.gnarl) r *= 1 + o.gnarl * (0.6 * Math.sin(3 * a + dist * 5 + phase) + 0.35 * Math.sin(5 * a - dist * 9 + phase));
          if (o.flare) r *= 1 + o.flare * Math.exp(-dist * 4.5) * (0.3 + 0.7 * Math.pow(0.5 + 0.5 * Math.cos((o.roots ?? 4) * a + phase), 2));   // buttress lobes, not a skirt
          if (o.collar) r *= 1 + o.collar * Math.exp(-dist * 9);                                                                           // swelling where a branch leaves its parent
          P.copy(pts[j]).addScaledVector(N, Math.cos(a) * r).addScaledVector(B, Math.sin(a) * r);
          this.p.push(P.x, P.y, P.z); this.b.push(k / sides * Math.PI * 2, dist + vOff, radii[j], 0);
        }
        pT.copy(T);
      }
      const last = pts.length - 1, tip = pts[last].clone().addScaledVector(T, radii[last] * 0.8);
      this.p.push(tip.x, tip.y, tip.z); this.b.push(0, dist + vOff, radii[last], 0);
      const tipI = this.p.length / 3 - 1;
      for (let j = 0; j < last; j++) for (let k = 0; k < sides; k++) { const a = base + j * sides + k, b = base + j * sides + (k + 1) % sides; this.i.push(a, b, b + sides, a, b + sides, a + sides); }
      for (let k = 0; k < sides; k++) this.i.push(base + last * sides + k, base + last * sides + (k + 1) % sides, tipI);
    }
    // bendK: the plant's wind coefficient (foliage material's userData.bendK), so wood and leaves move as one
    mesh(g, mat, bendK = 0) {
      for (let i = 3; i < this.b.length; i += 4) this.b[i] = bendK;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
      geo.setAttribute('aBark', new THREE.Float32BufferAttribute(this.b, 4));
      geo.setIndex(this.i); geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, mat);
      m.castShadow = m.receiveShadow = true;
      m.customDepthMaterial = barkDepth;
      g.add(m);
      return m;
    }
  }

  /* ================= generic tree grower ================= */
  // S.trunk and each entry of S.levels describe one branching level:
  //   len, r (radius, or ratio to the parent for levels), steps, wobble, up (bias per step), droop (grows toward the tip),
  //   taper (end radius / start radius), and for levels: end (forks at the parent's end), side (shoots along the parent),
  //   from/to (where along the parent), angle (from the parent), whorl (side shoots per ring), lenTip (length factor at the parent's tip).
  // S.foliage: geo, mat, from (first level that carries sprigs), per[] (sprigs per branch), span[] (start fraction per level),
  //   size [min,max], mix {tan, rnd, out, y}, hang (chain sprigs downward, for weeping trees).
  function growTree(g, S) {
    const tubes = new Tubes(), items = [], F = S.foliage, centre = v3(0, S.crownY, 0), UPV = v3(0, 1, 0);
    function foliageAlong(pts, lvl) {
      const li = lvl - F.from, n = Math.round((F.per[li] ?? F.per[F.per.length - 1]) * Q), f0 = (F.span && F.span[li]) ?? 0.25;
      for (let i = 0; i < n; i++) {
        const f = (f0 + (1 - f0) * rnd()) * (pts.length - 1), j = Math.min(Math.floor(f), pts.length - 2);
        const p = pts[j].clone().lerp(pts[j + 1], f - j), crown = p.clone().sub(centre).normalize();
        const axis = pts[j + 1].clone().sub(pts[j]).normalize().multiplyScalar(F.mix.tan).addScaledVector(randUnit(), F.mix.rnd).addScaledVector(crown, F.mix.out);
        axis.y += F.mix.y;
        const size = (F.size[0] + (F.size[1] - F.size[0]) * rnd()) * (S.scale ?? 1);
        items.push({ p, axis, outward: crown, face: randUnit(), s: size, phase: rnd() * 6.28, dist: p.distanceTo(centre) });
        if (F.hang) {                                     // weeping: a curtain of strands, each hanging from the last
          const jx = (rnd() - 0.5) * 0.06, jz = (rnd() - 0.5) * 0.06, nH = Math.round(F.hang * (0.6 + 0.6 * rnd()));
          for (let k = 1; k <= nH; k++) {
            const q = v3(p.x + jx * k, p.y - k * size * 0.92, p.z + jz * k);
            if (q.y < 0.35) break;
            items.push({ p: q, axis: v3(jx * 3, -1, jz * 3), outward: q.clone().sub(centre).normalize(), face: randUnit(), s: size, phase: rnd() * 6.28, dist: q.distanceTo(centre) });
          }
        }
      }
    }
    function child(p, d, az, ang, len, r, lvl, collar, pre) {
      const e1 = v3().crossVectors(d, Math.abs(d.y) < 0.9 ? UPV : v3(1, 0, 0)).normalize(), e2 = v3().crossVectors(d, e1);
      const nd = d.clone().multiplyScalar(Math.cos(ang)).addScaledVector(e1, Math.cos(az) * Math.sin(ang)).addScaledVector(e2, Math.sin(az) * Math.sin(ang));
      const L = S.levels[lvl];
      if (nd.y < (L.minY ?? -0.3)) nd.y = L.minY ?? -0.3;
      grow(p, nd.normalize(), len, r, lvl + 1, collar, pre);
    }
    // 'pre' carries the parent's path when this branch is its leader: the two are skinned as ONE tube,
    // so a trunk flows into its main limb with no seam, sleeve or cut end.
    function grow(p, dir, len, r, lvl, collar = 0, pre = null) {
      const L = lvl === 0 ? S.trunk : S.levels[lvl - 1], steps = L.steps ?? 5, taper = L.taper ?? 0.45;
      const pts = [p.clone()], rs = [r], d = dir.clone(), pos = p.clone();
      for (let i = 1; i <= steps; i++) {
        d.x += (rnd() - 0.5) * (L.wobble ?? 0.3); d.z += (rnd() - 0.5) * (L.wobble ?? 0.3);
        d.y += (L.up ?? 0) - (L.droop ?? 0) * i / steps;
        if (S.ceil && pos.y > S.ceil && d.y > 0.02) d.y = 0.02;       // flat-topped crowns
        d.normalize(); pos.addScaledVector(d, len / steps);
        pts.push(pos.clone()); rs.push(r * (1 - (1 - taper) * i / steps));
      }
      const N = S.levels[lvl], hasLeader = !!(N && N.leader && (N.end ?? 0) > 0);
      const opt = pre ? pre.opt : lvl === 0
        ? { sides: 16, gnarl: L.gnarl ?? 0.08, flare: L.flare ?? 0.6, roots: L.roots ?? 5, twist: L.twist ?? 0 }
        : { sides: lvl === 1 ? 10 : lvl === 2 ? 7 : 5, gnarl: lvl === 1 ? 0.06 : 0, collar };
      const allPts = pre ? pre.pts.concat(pts.slice(1)) : pts, allRs = pre ? pre.radii.concat(rs.slice(1)) : rs;
      if (!hasLeader) tubes.add(allPts, allRs, opt);
      if (lvl >= F.from) foliageAlong(pts, lvl);
      if (!N) return;
      const at = f => { const x = f * steps, j = Math.min(Math.floor(x), steps - 1), u = x - j; return { p: pts[j].clone().lerp(pts[j + 1], u), t: pts[j + 1].clone().sub(pts[j]).normalize(), r: rs[j] + (rs[j + 1] - rs[j]) * u }; };
      const nSide = Math.round(N.side ?? 0), rings = N.whorl ? Math.ceil(nSide / N.whorl) : 0;
      for (let k = 0; k < nSide; k++) {
        let f, az;
        if (N.whorl) { const ring = Math.floor(k / N.whorl); f = N.from + (N.upto - N.from) * (ring + 0.5) / rings; az = (k % N.whorl) * 6.283 / N.whorl + ring * 0.7 + rnd() * 0.3; }
        else { f = N.from + (N.upto - N.from) * (k + rnd() * 0.7) / nSide; az = k * 2.4 + rnd() * 0.8; }
        const a = at(Math.min(f, 0.999)), lenK = N.len * (1 - (1 - (N.lenTip ?? 1)) * f) * (0.8 + 0.4 * rnd()) * (S.scale ?? 1);
        // start inside the parent so the junction is buried, and never be thicker than the parent there
        child(a.p.addScaledVector(a.t, -a.r * 0.3), a.t, az, N.angle * (0.85 + 0.3 * rnd()), lenK, Math.min(a.r * 0.85, r * N.r * (1 - 0.5 * f)), lvl, 0.4);
      }
      const nEnd = N.end ?? 0, az0 = rnd() * 6.283;
      for (let c = 0; c < nEnd; c++) {
        const az = az0 + c * 6.283 / nEnd + (rnd() - 0.5) * 0.6, lenC = N.len * (0.8 + 0.4 * rnd()) * (S.scale ?? 1);
        // the first fork continues the parent as its leader, at a shallow angle and in the same tube
        if (c === 0 && hasLeader) child(pos.clone(), d, az, N.angle * 0.3, lenC, rs[steps] * 0.94, lvl, 0, { pts: allPts, radii: allRs, opt });
        else child(pos.clone().addScaledVector(d, -rs[steps] * 0.6), d, az, N.angle * (0.75 + 0.5 * rnd()), lenC, rs[steps] * N.r, lvl, 0.25);
      }
    }
    const T = S.trunk, sc = S.scale ?? 1;
    grow(v3(0, -0.25, 0), v3(T.lean ? T.lean[0] : 0.05, 1, T.lean ? T.lean[1] : 0.03).normalize(), (T.len + 0.25) * sc, T.r * sc, 0);
    // surface roots: short tubes running out and down from the trunk base
    for (let k = 0; k < (T.roots ?? 5); k++) {
      const a = k * 6.283 / (T.roots ?? 5) + rnd() * 0.5, c = Math.cos(a), s = Math.sin(a), R = T.r * sc, L = R * (1.5 + 1.3 * rnd()), bend = (rnd() - 0.5) * 0.5;
      const at = (f, y) => v3(c * (R * 0.4 + L * f) + s * bend * L * f * f, y, s * (R * 0.4 + L * f) - c * bend * L * f * f);
      if (T.flare > 0) tubes.add([at(0, 0.5 * R + 0.04), at(0.3, 0.2 * R), at(0.6, 0.05 * R), at(0.85, -0.03), at(1, -0.14)], [R * 0.5, R * 0.36, R * 0.24, R * 0.15, R * 0.06], { sides: 9, gnarl: 0.1 });
    }
    const far = items.reduce((m, it) => Math.max(m, it.dist), 0.001);
    for (const it of items) it.col = tint(0.5 + 0.5 * sstep(it.dist / far, 0.3, 0.95), F.spread ?? 0.3);
    tubes.mesh(g, S.bark, F.mat.userData.bendK);
    scatter(g, F.geo, F.mat, items);
  }

  /* ================= helpers for plants without visible branching ================= */
  // Sprigs in an ellipsoid layer: shrubs, hedges balls, flower heads.
  function blob(g, cy, rx, ry, rz, n, geo, mat, s0, s1, o = {}) {
    const items = [];
    for (let i = 0; i < Math.round(n * Q); i++) {
      const d = randUnit();
      if (!o.full && d.y < -0.3) d.y *= -0.5;                 // open underneath unless the plant is foliage to the ground
      d.normalize();
      const dep = (o.inner ?? 0.3) + (1 - (o.inner ?? 0.3)) * Math.sqrt(rnd());
      items.push({ p: v3(d.x * rx * dep, cy + d.y * ry * dep, d.z * rz * dep), outward: d, phase: rnd() * 6.28, axis: d.clone().addScaledVector(randUnit(), o.jitter ?? 0.5).add(v3(0, o.up ?? 0.3, 0)), face: randUnit(), s: s0 + (s1 - s0) * rnd(), col: tint(0.5 + 0.5 * dep, o.spread ?? 0.3) });
    }
    return scatter(g, geo, mat, items);
  }
  // Sprigs radiating from one point: young ones upright in the centre, old ones leaning out. Palms, agaves, ferns, grasses.
  function rosette(g, y0, n, geo, mat, s0, s1, tilt0, tilt1, o = {}) {
    const items = [];
    for (let i = 0; i < n; i++) {
      const t = (i + 0.5) / n, az = i * 2.39996 + rnd() * 0.3, tilt = tilt0 + (tilt1 - tilt0) * Math.pow(t, o.pow ?? 1) + (rnd() - 0.5) * 0.15;
      const out = v3(Math.cos(az), 0, Math.sin(az)), axis = v3(out.x * Math.sin(tilt), Math.cos(tilt), out.z * Math.sin(tilt));
      // the leaf plane faces up: 'face' is the up vector, which scatter() makes perpendicular to the axis
      items.push({ p: v3(out.x * (o.r ?? 0.02), y0, out.z * (o.r ?? 0.02)), axis, face: v3(0, 1, 0).addScaledVector(out, -0.2), outward: axis.clone().lerp(v3(0, 1, 0), 0.5).normalize(), s: s0 + (s1 - s0) * rnd(), phase: rnd() * 6.28, col: tint(0.72 + 0.28 * (1 - t), o.spread ?? 0.2) });
    }
    return scatter(g, geo, mat, items);
  }

  /* ================= species ================= */
  const F = {
    olive: () => fol('olive', { back: 0xd3dac6, backMix: 0.8, trans: 0.22, bend: 0.03, flutter: 0.012, height: 5, rough: 0.5 }),
    broad: () => fol('broad', { trans: 0.35, bend: 0.03, flutter: 0.012, height: 8, rough: 0.45 }),
    small: () => fol('small', { back: 0xc9d8a0, backMix: 0.4, trans: 0.5, bend: 0.06, flutter: 0.03, height: 8, rough: 0.5 }),
    conifer: () => fol('conifer', { trans: 0.10, bend: 0.06, flutter: 0.006, height: 9, rough: 0.8 }),
    willow: () => fol('willow', { back: 0xd0dcae, backMix: 0.5, trans: 0.4, bend: 0.10, flutter: 0.03, height: 6, rough: 0.5 }),
    frond: () => fol('frond', { trans: 0.3, bend: 0.08, flutter: 0.02, height: 8, rough: 0.5 }),
    low: () => fol('low', { trans: 0.4, bend: 0.0, flutter: 0.015, height: 1, rough: 0.6 }),
    waxy: () => fol('waxy', { trans: 0.15, bend: 0.0, flutter: 0.002, height: 1, rough: 0.35 }),
    bract: () => fol('bract', { trans: 0.55, bend: 0.01, flutter: 0.012, height: 3, rough: 0.7 }),
  };
  const species = {
    // Twisted trunk, four branching levels, airy silver-green dome.
    olive(g, o = {}) {
      const sc = o.scale ?? 1;
      growTree(g, { scale: sc, bark: BARK.olive, crownY: 2.9 * sc,
        trunk: { len: 1.35, r: 0.27, steps: 9, wobble: 0.28, up: 0.1, gnarl: 0.2, flare: 0.9, roots: 5, twist: 0.5, taper: 0.7 },
        levels: [
          { end: 4, leader: true, angle: 0.85, len: 1.55, r: 0.6, steps: 6, wobble: 0.45, up: 0.06 },
          { end: 3, side: 2, from: 0.35, upto: 0.75, angle: 0.7, len: 1.15, r: 0.62, steps: 4, wobble: 0.45, up: -0.02 },
          { end: 4, side: 2, from: 0.35, upto: 0.75, angle: 0.7, len: 0.8, r: 0.62, steps: 4, wobble: 0.45, up: -0.02 },
        ],
        foliage: { geo: sprig('olive', SPRIG.olive), mat: F.olive(), from: 2, per: [34, 40], span: [0.45, 0.2], size: [0.22, 0.37], mix: { tan: 0.55, rnd: 0.9, out: 0.45, y: -0.18 } } });
    },
    // Short massive trunk, wide spreading limbs, dense dark dome.
    oak(g, o = {}) {
      const sc = o.scale ?? 1;
      growTree(g, { scale: sc, bark: BARK.oak, crownY: 4.6 * sc,
        trunk: { len: 2.1, r: 0.36, steps: 8, wobble: 0.12, up: 0.2, gnarl: 0.12, flare: 0.8, roots: 6, taper: 0.8 },
        levels: [
          { end: 4, leader: true, side: 2, from: 0.55, upto: 0.9, angle: 0.9, len: 2.5, r: 0.62, steps: 6, wobble: 0.4, up: 0.06 },
          { end: 3, side: 2, from: 0.3, upto: 0.8, angle: 0.75, len: 1.7, r: 0.62, steps: 5, wobble: 0.45, up: 0.02 },
          { end: 3, side: 2, from: 0.3, upto: 0.8, angle: 0.75, len: 1.05, r: 0.62, steps: 4, wobble: 0.5 },
        ],
        foliage: { geo: sprig('oak', SPRIG.broad(0x2a4f24, 0x4a7a30)), mat: F.broad(), from: 2, per: [14, 30], span: [0.4, 0.15], size: [0.3, 0.46], mix: { tan: 0.5, rnd: 0.9, out: 0.5, y: 0.05 } } });
    },
    // Slender white trunk to the top, thin ascending branches with drooping tips, light fluttering leaves.
    birch(g, o = {}) {
      const sc = o.scale ?? 1;
      growTree(g, { scale: sc, bark: BARK.birch, crownY: 5.2 * sc,
        trunk: { len: 8, r: 0.14, steps: 14, wobble: 0.07, up: 0.3, gnarl: 0.03, flare: 0.35, roots: 4, taper: 0.12, lean: [0.1, 0.04] },
        levels: [
          { side: 20, from: 0.32, upto: 0.97, angle: 0.75, len: 2.3, lenTip: 0.3, r: 0.4, steps: 6, wobble: 0.3, up: 0.05, droop: 0.22 },
          { side: 5, from: 0.3, upto: 1, angle: 0.8, len: 0.9, r: 0.5, steps: 4, wobble: 0.4, droop: 0.45, minY: -0.9 },
        ],
        foliage: { geo: sprig('small', SPRIG.small), mat: F.small(), from: 1, per: [6, 14], span: [0.5, 0.1], size: [0.22, 0.34], mix: { tan: 0.6, rnd: 0.6, out: 0.2, y: -0.45 }, spread: 0.35 } });
    },
    // Short trunk, spreading limbs, long curtains of hanging strands.
    willow(g, o = {}) {
      const sc = o.scale ?? 1;
      growTree(g, { scale: sc, bark: BARK.grey, crownY: 4.2 * sc,
        trunk: { len: 2.3, r: 0.32, steps: 8, wobble: 0.15, up: 0.2, gnarl: 0.1, flare: 0.7, roots: 5, taper: 0.8 },
        levels: [
          { end: 4, leader: true, angle: 0.8, len: 2.4, r: 0.6, steps: 6, wobble: 0.35, up: 0.1 },
          { end: 3, side: 2, from: 0.4, upto: 0.8, angle: 0.75, len: 1.8, r: 0.6, steps: 5, wobble: 0.4, droop: 0.25 },
          { end: 2, side: 5, from: 0.2, upto: 0.95, angle: 0.9, len: 1.0, r: 0.6, steps: 4, wobble: 0.4, droop: 0.8, minY: -0.95 },
        ],
        foliage: { geo: sprig('willow', SPRIG.willow), mat: F.willow(), from: 3, per: [7], span: [0.2], size: [0.5, 0.7], mix: { tan: 0.2, rnd: 0.25, out: 0.1, y: -1 }, hang: 6 } });
    },
    // Tall bare trunk, heavy limbs fanning into a flat umbrella of needle tufts.
    stonePine(g, o = {}) {
      const sc = o.scale ?? 1;
      growTree(g, { scale: sc, bark: BARK.pine, crownY: 7.2 * sc, ceil: 8.4 * sc,
        trunk: { len: 6.4, r: 0.26, steps: 12, wobble: 0.08, up: 0.3, gnarl: 0.05, flare: 0.5, roots: 5, taper: 0.72, lean: [0.12, -0.05] },
        levels: [
          { end: 6, leader: true, angle: 1.05, len: 2.5, r: 0.5, steps: 6, wobble: 0.3, up: 0.12 },
          { end: 3, side: 2, from: 0.4, upto: 0.85, angle: 0.8, len: 1.4, r: 0.6, steps: 4, wobble: 0.4, up: 0.08 },
          { end: 3, side: 1, from: 0.5, upto: 0.8, angle: 0.75, len: 0.8, r: 0.62, steps: 3, wobble: 0.4, up: 0.08 },
        ],
        foliage: { geo: sprig('pine', SPRIG.pine), mat: F.conifer(), from: 2, per: [7, 15], span: [0.5, 0.2], size: [0.32, 0.46], mix: { tan: 0.6, rnd: 0.5, out: 0.3, y: 0.3 } } });
    },
    // Straight leader, whorls of drooping branches that shorten toward the top: a cone.
    spruce(g, o = {}) {
      const sc = o.scale ?? 1;
      growTree(g, { scale: sc, bark: BARK.grey, crownY: 4.5 * sc,
        trunk: { len: 9.5, r: 0.17, steps: 14, wobble: 0.02, up: 0.5, gnarl: 0.02, flare: 0.4, roots: 5, taper: 0.06 },
        levels: [
          { side: 45, whorl: 5, from: 0.1, upto: 0.98, angle: 1.5, len: 2.6, lenTip: 0.1, r: 0.32, steps: 6, wobble: 0.12, droop: 0.12, up: 0.04, minY: -0.6 },
          { side: 11, from: 0.2, upto: 1, angle: 0.95, len: 0.75, lenTip: 0.5, r: 0.5, steps: 3, wobble: 0.2, droop: 0.2, minY: -0.8 },
        ],
        foliage: { geo: sprig('spruce', SPRIG.spruce), mat: F.conifer(), from: 1, per: [16, 9], span: [0.2, 0.05], size: [0.42, 0.62], mix: { tan: 0.9, rnd: 0.4, out: 0.0, y: -0.15 } } });
    },
    // Hidden branching: sprigs on a narrow column, pointing up, over a dark core.
    cypress(g, o = {}) {
      const H = o.height ?? 7, R = 0.26 + H * 0.035, y0 = 0.5, Hc = H - y0, sA = rnd() * 6.28, sB = rnd() * 6.28;
      const prof = t => R * Math.pow(1 - t, 0.45) * (0.5 + 0.5 * sstep(t, 0, 0.2));
      const items = [], n = Math.round(3200 * Q * H / 6);
      while (items.length < n) {
        const t = rnd();
        if (rnd() > prof(t) / R + 0.12) continue;
        const th = rnd() * 6.283, dep = 1 - 0.6 * rnd() * rnd(), lump = 1 + 0.15 * Math.sin(3 * th + t * 9 + sA) + 0.08 * Math.sin(7 * th - t * 15 + sB);
        const out = v3(Math.cos(th), 0, Math.sin(th)), p = out.clone().multiplyScalar(prof(t) * lump * dep);
        p.y = y0 + t * Hc;
        const crown = out.clone(); crown.y = 0.2 + 0.6 * t; crown.normalize();
        const ao = 0.38 + 0.62 * sstep(dep, 0.45, 1), warm = rnd();
        items.push({ p, outward: crown, phase: rnd() * 6.28, s: (0.22 + 0.15 * rnd()) * (1 - 0.25 * t), axis: v3(0, 1, 0).addScaledVector(out, 0.3 + 0.45 * rnd()).addScaledVector(randUnit(), 0.25), face: out.clone().addScaledVector(randUnit(), 0.6), col: new THREE.Color(ao * (0.8 + 0.6 * warm), ao * (0.9 + 0.3 * warm), ao * (0.8 + 0.25 * rnd())) });
      }
      scatter(g, sprig('cypress', SPRIG.cypress), F.conifer(), items);
      const pts = [];
      for (let i = 0; i <= 16; i++) { const t = i / 16; pts.push(new THREE.Vector2(Math.max(prof(t) * 0.7, 0.02), y0 + t * Hc * 0.97)); }
      const core = new THREE.Mesh(new THREE.LatheGeometry(pts, 10), new THREE.MeshStandardMaterial({ color: 0x10180f, roughness: 1 }));
      core.castShadow = true; g.add(core);
      const t = new Tubes(); t.add([v3(0, -0.2, 0), v3(0, 0.4, 0), v3(0, y0 + 0.6, 0)], [0.13, 0.11, 0.08], { sides: 10, flare: 0.5, roots: 5 }); t.mesh(g, BARK.grey, F.conifer().userData.bendK);
    },
    // Ringed trunk of constant girth, a crown of arching fronds from one point.
    datePalm(g, o = {}) {
      const H = o.height ?? 6.5, t = new Tubes(), pts = [], rs = [], lx = 0.6 + rnd() * 0.5, az = rnd() * 6.28;
      for (let i = 0; i <= 12; i++) { const f = i / 12; pts.push(v3(Math.cos(az) * lx * f * f, -0.2 + (H + 0.2) * f, Math.sin(az) * lx * f * f)); rs.push(0.24 * (1 + 0.35 * Math.exp(-f * 9)) * (1 - 0.12 * f)); }
      t.add(pts, rs, { sides: 14, flare: 0.25, roots: 9 });
      t.mesh(g, BARK.palm);
      const top = pts[12], crown = new THREE.Object3D();
      crown.position.copy(top); g.add(crown);
      const boot = new THREE.Mesh(new THREE.SphereGeometry(0.34, 12, 8), BARK.palm);       // the swollen crown base
      boot.geometry.setAttribute('aBark', new THREE.Float32BufferAttribute(new Float32Array(boot.geometry.attributes.position.count * 4).fill(0), 4));
      boot.scale.set(1, 0.9, 1); boot.castShadow = true; crown.add(boot);
      rosette(crown, 0.1, Math.round(Math.max(18, 30 * Q)), sprig('frond', SPRIG.frond), F.frond(), 2.6, 3.4, 0.15, 2.0, { pow: 1.3, r: 0.12 });
    },
    // Clipped evergreen ball: small waxy leaves, dense, over a dark core.
    boxwood(g, o = {}) {
      const r = o.radius ?? 0.6;
      const core = new THREE.Mesh(new THREE.SphereGeometry(r * 0.72, 12, 8), new THREE.MeshStandardMaterial({ color: 0x0f1a0d, roughness: 1 }));
      core.position.y = r * 0.95; core.castShadow = true; g.add(core);
      blob(g, r * 0.95, r * 0.9, r * 0.9, r * 0.9, 1100 * r / 0.6, sprig('box', SPRIG.broad(0x1f4a1f, 0x3f7a2e)), F.waxy(), 0.1, 0.16, { jitter: 0.35, up: 0.05, spread: 0.2, full: true, inner: 0.75 });
    },
    // A low dome of grey stems, each ending in a purple spike.
    lavender(g, o = {}) {
      const r = o.radius ?? 0.45;
      rosette(g, 0.02, Math.round(170 * Q), sprig('lavender', SPRIG.lavender), F.low(), 0.42, 0.62, 0.05, 1.15, { pow: 0.8, r: r * 0.25, spread: 0.25 });
    },
    // Arching shrub smothered in magenta bracts.
    bougainvillea(g, o = {}) {
      const r = o.radius ?? 0.9;
      const t = new Tubes();
      for (let k = 0; k < 5; k++) { const a = k * 1.26 + rnd(), pts = [v3(0, -0.1, 0), v3(Math.cos(a) * r * 0.25, r * 0.7, Math.sin(a) * r * 0.25), v3(Math.cos(a) * r * 0.7, r * 1.15, Math.sin(a) * r * 0.7)]; t.add(pts, [0.035, 0.022, 0.01], { sides: 5 }); }
      t.mesh(g, BARK.grey, F.broad().userData.bendK);
      blob(g, r * 0.95, r, r * 0.75, r, 230, sprig('bleaf', SPRIG.broad(0x2f5a2a, 0x4f8a3a)), F.broad(), 0.18, 0.28);
      blob(g, r * 1.0, r * 1.05, r * 0.8, r * 1.05, 330, sprig('bract', SPRIG.bract), F.bract(), 0.16, 0.26);
    },
    // A rosette of thick blue-grey blades.
    agave(g, o = {}) {
      rosette(g, 0.02, 26, sprig('agave', SPRIG.agave), F.waxy(), (o.size ?? 0.7) * 0.8, (o.size ?? 0.7) * 1.1, 0.08, 1.35, { pow: 0.9, r: 0.03, spread: 0.12 });
    },
    // A shuttlecock of arching fronds.
    fern(g, o = {}) {
      rosette(g, 0.03, 16, sprig('fern', SPRIG.fern), F.low(), (o.size ?? 0.7) * 0.8, (o.size ?? 0.7) * 1.15, 0.35, 1.25, { r: 0.03 });
    },
    // A patch of grass tufts; dry straw tips by default, pass o.lush for green.
    grass(g, o = {}) {
      const r = o.radius ?? 0.8, items = [], geo = sprig(o.lush ? 'grassL' : 'grass', o.lush ? SPRIG.grass(0x2f5a1f, 0x7aa83a) : SPRIG.grass());
      for (let i = 0; i < Math.round((o.count ?? 60) * Q); i++) { const a = rnd() * 6.283, d = r * Math.sqrt(rnd()); items.push({ p: v3(Math.cos(a) * d, 0, Math.sin(a) * d), axis: v3((rnd() - 0.5) * 0.3, 1, (rnd() - 0.5) * 0.3), face: randUnit(), s: (o.height ?? 0.35) * (0.6 + 0.8 * rnd()), outward: v3(0, 1, 0), phase: rnd() * 6.28, col: tint(0.85, 0.4) }); }
      scatter(g, geo, F.low(), items, false);
    },
    // A scatter of daisies and poppies among grass.
    flowers(g, o = {}) {
      const r = o.radius ?? 0.8;
      const kinds = [['daisy', SPRIG.flower(0xffffff, 0xf4f1e6, 12, 0.25, 0xf2c21a)], ['poppy', SPRIG.flower(0xd9281e, 0xf0503a, 5, 0.75, 0x2a1a1a)], ['cornflower', SPRIG.flower(0x3f5fd0, 0x7a94f0, 9, 0.45, 0x2a2a6a)]];
      for (const [key, maker] of kinds) {
        const items = [];
        for (let i = 0; i < Math.round((o.count ?? 16) * Q); i++) { const a = rnd() * 6.283, d = r * Math.sqrt(rnd()); items.push({ p: v3(Math.cos(a) * d, 0, Math.sin(a) * d), axis: v3((rnd() - 0.5) * 0.35, 1, (rnd() - 0.5) * 0.35), face: randUnit(), s: 0.26 + 0.2 * rnd(), outward: v3(0, 1, 0), phase: rnd() * 6.28, col: tint(0.95, 0.15) }); }
        scatter(g, sprig(key, maker), F.low(), items);
      }
      species.grass(g, { radius: r, count: 40, lush: true, height: 0.28 });
    },
  };

  return {
    uniforms: U, species: Object.keys(species), bark: BARK,
    // Build one plant at (x, z). opts: scale, height, radius, size or count, depending on the species. Returns the object that holds it.
    plant(name, x = 0, z = 0, opts = {}) {
      if (!species[name]) throw new Error('Unknown species "' + name + '". Known: ' + Object.keys(species).join(', '));
      const g = new THREE.Object3D();
      g.position.set(x, opts.y ?? 0, z);
      g.rotation.y = opts.yaw ?? rnd() * 6.283;
      const build = species[name];
      build(g, opts);
      scene.add(g);
      return g;
    },
    update(dt) { U.uTime.value += dt; },
    // The toolkit, for building species that are not in the list.
    toolkit: { Geo, leaf, blade, twig, Tubes, scatter, blob, rosette, growTree, foliage, barkMat, tint, rnd, randUnit, sprig },
  };
}
```
