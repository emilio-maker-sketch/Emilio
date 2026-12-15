// The Tollense world: one valley (today and c. 1250 BC), a dark "studio" for close examination of finds,
// and a painted map table. All three live in one scene at different heights; the camera flies between them.
import * as THREE from 'three';
import * as A from './assets.js';
import { rng, clamp01, lerp } from './lib/math.js';
import MAPINFO from './tex/map.js';

// ------------------------------------------------------------------ valley geometry
export const xr = (z) => 14 * Math.sin(z / 48) + 6 * Math.sin(z / 19 + 1.3);       // river centre line
const hash = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
function vnoise(x, z) {
  const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi, u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  return lerp(lerp(hash(xi, zi), hash(xi + 1, zi), u), lerp(hash(xi, zi + 1), hash(xi + 1, zi + 1), u), v);
}
const ss = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const WATER = -0.25;
// excavation trenches (x0, z0, x1, z1) on the east bank; the terrain is cut open there
export const TRENCH = [[xr(21) + 5.5, 15, xr(21) + 12.5, 27]];
export const TRENCH_FLOOR = -0.95, DIG_GROUND = 0.45;
export function h(x, z) {
  const d = Math.abs(x - xr(z));
  let y;
  if (d < 4.5) y = -1.3 * (1 - (d / 4.5) ** 2) + 0.3;
  else y = 0.3 + 0.3 * ss(4.5, 12, d) + 26 * Math.pow(ss(70, 200, d), 1.3) + 3.2 * (vnoise(x / 38, z / 38) - 0.5) * ss(30, 110, d)
    + 0.18 * (vnoise(x / 6, z / 6) - 0.5) * ss(6, 14, d);
  for (const [x0, z0, x1, z1] of TRENCH) { // flatten the dig area
    const k = Math.min(ss(x0 - 3, x0 - 0.5, x), ss(-x1 - 3, -x1 - 0.5, -x), ss(z0 - 3, z0 - 0.5, z), ss(-z1 - 3, -z1 - 0.5, -z));
    y = lerp(y, DIG_GROUND, k);
  }
  return y;
}
export const FIND = (() => { const z = -22, x = xr(z) + 3.55; return [x, h(x, z) + 0.015, z]; })();   // where the 1996 bone lay
export const CAUSE_Z = 74;
export const CLEAR = [[-136, -6, 16], [-126, -13, 14], [-136, 0, 14]]; // camera positions kept free of trees
export const FARMS = [[-95, -30, 0.3], [-110, 20, 1.2], [95, 150, -0.4], [110, 40, 0.9], [-90, 140, 0.1], [80, -60, 1.6]];                                                                          // the causeway crossing

const NOISE = `
float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(hh(i), hh(i+vec2(1,0)), f.x), mix(hh(i+vec2(0,1)), hh(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += a * vn(p); p *= 2.03; a *= 0.5; } return s; }
`;
function holeShader(mat, holes, uniforms = {}, texture = false) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uHoles = { value: holes.map((r) => new THREE.Vector4(...r)) };
    Object.assign(sh.uniforms, uniforms);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW;\nuniform vec4 uHoles[${holes.length}];`)
      .replace('void main() {', `void main() {\nfor (int i = 0; i < ${holes.length}; i++) { vec4 q = uHoles[i]; if (vW.x > q.x && vW.x < q.z && vW.z > q.y && vW.z < q.w) discard; }`);
    if (texture) sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + NOISE)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float big = fbm(vW.xz * 0.045), mid = fbm(vW.xz * 0.6), fine = vn(vW.xz * 9.0);
        diffuseColor.rgb *= 0.78 + 0.32 * big + 0.16 * (mid - 0.5) + 0.08 * (fine - 0.5);
        diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.08, 1.0, 0.78), smoothstep(0.55, 0.8, fbm(vW.xz * 0.12 + 7.0)) * 0.6);`);
  };
  return mat;
}

export function buildValley(scene) {
  const G = new THREE.Group(); scene.add(G);
  // terrain
  const S = 560, N = 280, geo = new THREE.PlaneGeometry(S, S, N, N); geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color();
  const mud = new THREE.Color(0x5a4630), meadow = new THREE.Color(0x7d8f45), meadow2 = new THREE.Color(0x96a256), hill = new THREE.Color(0x5f7037), wet = new THREE.Color(0x6f7a3c), digC = new THREE.Color(0x6a5a40);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i) + 40, y = h(x, z); p.setY(i, y); p.setZ(i, z);
    const d = Math.abs(x - xr(z)), n = vnoise(x / 9, z / 9);
    c.copy(meadow).lerp(meadow2, n * 0.8).lerp(hill, ss(60, 160, d)).lerp(wet, (1 - ss(5, 16, d)) * 0.7).lerp(mud, 1 - ss(3.6, 5.0, d));
    for (const [x0, z0, x1, z1] of TRENCH) if (x > x0 - 1.2 && x < x1 + 1.2 && z > z0 - 1.2 && z < z1 + 1.2) c.lerp(digC, 0.85);
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
  const terrain = new THREE.Mesh(geo, holeShader(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96 }), TRENCH, {}, true));
  terrain.receiveShadow = true; G.add(terrain);
  // water: only inside the channel
  const wgeo = new THREE.PlaneGeometry(S, S, 1, 1); wgeo.rotateX(-Math.PI / 2); wgeo.translate(0, WATER, 40);
  const uT = { value: 0 };
  const wmat = new THREE.MeshStandardMaterial({ color: 0x3d4a3e, roughness: 0.12, metalness: 0.1, transparent: true, opacity: 0.93 });
  wmat.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uT;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform float uT;\nfloat xr(float z){return 14.0*sin(z/48.0)+6.0*sin(z/19.0+1.3);}')
      .replace('void main() {', 'void main() {\nif (abs(vW.x - xr(vW.z)) > 4.6) discard;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        vec2 q = vW.xz; float a = uT * 0.6;
        vec3 pn = vec3(0.05 * sin(q.x * 1.7 + a * 1.3) + 0.03 * sin(q.y * 2.3 - a * 2.1 + q.x * 0.7), 1.0, 0.05 * cos(q.y * 1.9 - a) + 0.03 * cos(q.x * 2.9 + a * 1.7));
        normal = normalize((viewMatrix * vec4(normalize(pn), 0.0)).xyz);`);
  };
  const water = new THREE.Mesh(wgeo, wmat); water.receiveShadow = true; G.add(water);

  // instanced scatter helper
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), Sc = new THREE.Vector3(), E = new THREE.Euler();
  function scatter(geo, n, place, material = A.mat.vcol, cast = true) {
    const im = new THREE.InstancedMesh(geo, material, n), base = [];
    for (let i = 0; i < n; i++) { const [x, y, z, s, ry] = place(i); base.push([x, y, z, s, ry]); M4.compose(V.set(x, y, z), Q.setFromEuler(E.set(0, ry, 0)), Sc.setScalar(s)); im.setMatrixAt(i, M4); }
    const cc = new THREE.Color(); for (let i = 0; i < n; i++) { const k = 0.78 + r() * 0.4; cc.setRGB(k * (0.95 + r() * 0.1), k, k * (0.9 + r() * 0.12)); im.setColorAt(i, cc); }
    im.castShadow = cast; im.receiveShadow = true; im.userData.base = base; G.add(im); return im;
  }
  const r = rng(5);
  const treeSpot = (minD, forest) => () => {
    for (let k = 0; k < 200; k++) {
      const x = (r() - 0.5) * 520, z = (r() - 0.5) * 520 + 40, d = Math.abs(x - xr(z));
      if (d < minD) continue; if (forest && vnoise(x / 60 + 3, z / 60) < 0.42) continue;
      if (x > TRENCH[0][0] - 12 && x < TRENCH[0][2] + 12 && z > TRENCH[0][1] - 12 && z < TRENCH[0][3] + 12) continue;
      if (Math.abs(z - CAUSE_Z) < 8 && d < 70) continue; if (Math.hypot(x - xr(CAUSE_Z), z - CAUSE_Z) < 50) continue; if (FARMS.some(([fx, fz]) => Math.hypot(x - fx, z - fz) < 24)) continue; if (CLEAR.some(([fx, fz, r_]) => Math.hypot(x - fx, z - fz) < r_)) continue;
      return [x, h(x, z) - 0.2, z, 0.8 + r() * 0.6, r() * 6.28];
    }
    return [0, -50, 0, 0.01, 0];
  };
  const trees = {
    today: [scatter(A.treeDeciduous(1), 260, treeSpot(55, true)), scatter(A.treePine(2), 90, treeSpot(80, true)), scatter(A.treeDeciduous(3), 60, treeSpot(9, false))],
    past: [scatter(A.treeDeciduous(4), 700, treeSpot(22, false)), scatter(A.treePine(5), 260, treeSpot(40, false)), scatter(A.treeDeciduous(6), 160, treeSpot(9, false))],
  };
  // reeds along both banks
  const reeds = scatter(A.reedClump(3), 2600, () => {
    const z = (r() - 0.5) * 420 + 40, side = r() < 0.5 ? -1 : 1, x = xr(z) + side * (4.3 + r() * 3.2);
    if (Math.abs(z - FIND[2]) < 7 && side > 0) return [x, -40, z, 0.01, 0];
    if (z > TRENCH[0][1] - 4 && z < TRENCH[0][3] + 4 && side > 0) return [x, -40, z, 0.01, 0];
    return [x, h(x, z) - 0.05, z, 0.7 + r() * 0.6, r() * 6.28];
  }, A.mat.vcol, false);
  // cows (today only)
  const cows = scatter(A.cow(1), 16, (i) => { const z = -60 + i * 9 + r() * 5, x = xr(z) - 18 - r() * 30; return [x, h(x, z), z, 1, r() * 6.28]; });
  const cows2 = scatter(A.cow(3), 10, (i) => { const z = 120 + i * 8, x = xr(z) + 20 + r() * 25; return [x, h(x, z), z, 1, r() * 6.28]; });
  // trench walls (peat above, grey sand below) and floor
  const dig = new THREE.Group(); G.add(dig);
  const [x0, z0, x1, z1] = TRENCH[0], top = DIG_GROUND, peatB = top - 0.85;
  const wall = (cx, cz, sx, sz, y0, y1, color) => { const m = new THREE.Mesh(new THREE.BoxGeometry(sx, y1 - y0, sz), new THREE.MeshStandardMaterial({ color, roughness: 1 }));
    m.position.set(cx, (y0 + y1) / 2, cz); m.receiveShadow = true; dig.add(m); };
  for (const [y0, y1, color] of [[peatB, top, A.C.peat], [TRENCH_FLOOR, peatB, 0x6d6450]]) {
    wall((x0 + x1) / 2, z0 - 0.15, x1 - x0 + 0.3, 0.3, y0, y1, color); wall((x0 + x1) / 2, z1 + 0.15, x1 - x0 + 0.3, 0.3, y0, y1, color);
    wall(x0 - 0.15, (z0 + z1) / 2, 0.3, z1 - z0, y0, y1, color); wall(x1 + 0.15, (z0 + z1) / 2, 0.3, z1 - z0, y0, y1, color);
  }
  const floor = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.1, z1 - z0), new THREE.MeshStandardMaterial({ color: 0x4e4334, roughness: 1 }));
  floor.position.set((x0 + x1) / 2, TRENCH_FLOOR - 0.05, (z0 + z1) / 2); floor.receiveShadow = true; dig.add(floor);
  // excavation grid strings
  const gm = new THREE.LineBasicMaterial({ color: 0xf2efe6, transparent: true, opacity: 0.75 }), gp = [];
  for (let x = Math.ceil(x0); x <= x1; x++) gp.push(x, top + 0.02, z0, x, top + 0.02, z1);
  for (let z = Math.ceil(z0); z <= z1; z++) gp.push(x0, top + 0.02, z, x1, top + 0.02, z);
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); dig.add(new THREE.LineSegments(gg, gm));
  // bones in the trench: a dense 3 x 4 m patch (the "12 square metres") plus a looser spread
  const patch = [x0 + 1.5, z0 + 6.5, x0 + 4.5, z0 + 10.5];
  const rb = rng(9), bones = [], Bn = 1478;
  const boneSets = [[A.longBone(), 620], [A.ribBone(), 420], [A.smallBone(), 398], [A.skullLow(), 40]];
  const boneMeshes = boneSets.map(([g, n], k) => {
    const im = new THREE.InstancedMesh(g, k === 3 ? A.mat.vcol : A.mat.bone, n); im.castShadow = true; im.receiveShadow = true;
    for (let i = 0; i < n; i++) {
      const x = lerp(patch[0], patch[2], rb()), z = lerp(patch[1], patch[3], rb()), y = TRENCH_FLOOR + 0.03 + rb() * 0.12;
      M4.compose(V.set(x, y, z), Q.setFromEuler(E.set((rb() - 0.5) * 0.6, rb() * 6.28, (rb() - 0.5) * 0.6)), Sc.setScalar(0.85 + rb() * 0.3)); im.setMatrixAt(i, M4);
    }
    dig.add(im); return im;
  });
  const spread = new THREE.InstancedMesh(A.longBone(), A.mat.bone, 260); spread.castShadow = true;
  for (let i = 0; i < 260; i++) { let x, z; do { x = lerp(x0 + 0.3, x1 - 0.3, rb()); z = lerp(z0 + 0.3, z1 - 0.3, rb()); } while (x > patch[0] - 0.2 && x < patch[2] + 0.2 && z > patch[1] - 0.2 && z < patch[3] + 0.2);
    M4.compose(V.set(x, TRENCH_FLOOR + 0.03, z), Q.setFromEuler(E.set(0, rb() * 6.28, (rb() - 0.5) * 0.4)), Sc.setScalar(0.9)); spread.setMatrixAt(i, M4); }
  dig.add(spread);
  // glowing outline for the 12 m2 patch
  const glow = (pts, color = 0xffc040) => { const g = new THREE.BufferGeometry().setFromPoints(pts.map((q) => new THREE.Vector3(...q)));
    const m = new THREE.Line(g, new THREE.LineBasicMaterial({ color: new THREE.Color(color).multiplyScalar(2.5), transparent: true, opacity: 0 })); G.add(m); return m; };
  const py = TRENCH_FLOOR + 0.25;
  const patchLine = glow([[patch[0], py, patch[1]], [patch[2], py, patch[1]], [patch[2], py, patch[3]], [patch[0], py, patch[3]], [patch[0], py, patch[1]]]);

  // the 1996 find: humerus with a flint arrowhead, half out of the mud
  const find = new THREE.Group(); find.position.set(FIND[0], FIND[1] + 0.03, FIND[2]); find.rotation.set(0.0, 0.5, 0.12); G.add(find);
  const hum = new THREE.Mesh(A.humerusGeometry(), new THREE.MeshStandardMaterial({ color: 0x5f4630, roughness: 0.5 })); hum.castShadow = true; hum.receiveShadow = true; find.add(hum);
  const fl = new THREE.Mesh(A.flintArrowhead(1.0), A.mat.flint); fl.position.set(0.03, 0.03, 0.0); fl.rotation.set(0.25, 0.0, Math.PI - 0.5); fl.castShadow = true; find.add(fl);
  { // a detailed patch of wet riverbank mud around the find, with pebbles and broken reed stalks
    const R = 2.6, N = 140, mg = new THREE.PlaneGeometry(R * 2, R * 2, N, N); mg.rotateX(-Math.PI / 2);
    const mp = mg.attributes.position, mc = new Float32Array(mp.count * 3), c1 = new THREE.Color(0x3b2e20), c2 = new THREE.Color(0x5e4a32), c3 = new THREE.Color(0x6e6a3a), cc = new THREE.Color();
    for (let i = 0; i < mp.count; i++) {
      const x = mp.getX(i) + FIND[0], z = mp.getZ(i) + FIND[2], base = h(x, z), d = Math.abs(x - xr(z));
      const n1 = vnoise(x * 7, z * 7), n2 = vnoise(x * 23 + 5, z * 23), ridge = Math.sin((x - xr(z)) * 30 + n1 * 3) * 0.004;
      const rr = Math.hypot(mp.getX(i), mp.getZ(i)) / R; const y = base + 0.035 + (n1 - 0.5) * 0.03 + (n2 - 0.5) * 0.008 + ridge - ss(0.6, 0.98, rr) * 0.2;
      mp.setXYZ(i, x, Math.max(y, WATER - 0.03), z);
      cc.copy(c1).lerp(c2, ss(3.4, 4.6, d) * 0.8 + n2 * 0.2).lerp(c3, ss(4.4, 5.4, d) * 0.7);
      mc[i * 3] = cc.r; mc[i * 3 + 1] = cc.g; mc[i * 3 + 2] = cc.b;
    }
    mg.setAttribute('color', new THREE.BufferAttribute(mc, 3)); mg.computeVertexNormals();
    const mud = new THREE.Mesh(mg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.42, metalness: 0.05 }));
    mud.receiveShadow = true; G.add(mud);
    const rp = rng(17), peb = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.012, 1), new THREE.MeshStandardMaterial({ color: 0x6e685c, roughness: 0.55 }), 160), M = new THREE.Matrix4();
    for (let i = 0; i < 160; i++) { let x, z; do { x = FIND[0] + (rp() - 0.5) * 3.0; z = FIND[2] + (rp() - 0.5) * 3.0; } while (Math.abs(x - xr(z)) < 3.55 || Math.hypot(x - FIND[0], z - FIND[2]) > 1.6); const s = 0.4 + rp() * 1.2;
      M.compose(new THREE.Vector3(x, Math.max(h(x, z) + 0.035, WATER), z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rp(), rp() * 6, rp())), new THREE.Vector3(s, s * 0.6, s)); peb.setMatrixAt(i, M); }
    peb.castShadow = true; peb.receiveShadow = true; G.add(peb);
    const st = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.004, 0.005, 0.5, 5), new THREE.MeshStandardMaterial({ color: 0x9a8a5a, roughness: 0.8 }), 40);
    for (let i = 0; i < 40; i++) { const a = rp() * 6.28, rr = 0.9 + rp() * 1.6, x = FIND[0] + Math.cos(a) * rr + 0.8, z = FIND[2] + Math.sin(a) * rr;
      M.compose(new THREE.Vector3(x, h(x, z) + 0.05, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((rp() - 0.5) * 2.6, rp() * 6, (rp() - 0.5) * 1.2)), new THREE.Vector3(1, 0.4 + rp(), 1)); st.setMatrixAt(i, M); }
    st.castShadow = true; G.add(st);
  }
  // the 1996 volunteer: a small modern figure walking the bank (no likeness)
  const walker = new THREE.Mesh(A.modernWalker(), A.mat.vcol); walker.castShadow = true; G.add(walker);

  // the causeway: posts and stones across the floodplain (about 120 m)
  const cx0 = xr(CAUSE_Z) - 60, rc = rng(21);
  const posts = scatter(new THREE.CylinderGeometry(0.09, 0.11, 1.2, 6), 200, (i) => { const x = cx0 + (i >> 1) * 1.2 + rc() * 0.2, z = CAUSE_Z + ((i & 1) ? 1.1 : -1.1) + (rc() - 0.5) * 0.2;
    return [x, h(x, z) - 0.2, z, 1, 0]; }, new THREE.MeshStandardMaterial({ color: 0x5a4330, roughness: 0.9 }));
  const stones = scatter(new THREE.IcosahedronGeometry(0.22, 0), 420, () => { const x = cx0 + rc() * 120, z = CAUSE_Z + (rc() - 0.5) * 1.9;
    return [x, h(x, z) + 0.02, z, 0.6 + rc() * 0.7, rc() * 6]; }, new THREE.MeshStandardMaterial({ color: 0x8a8578, roughness: 0.9, flatShading: true }));
  const causeLine = glow([[cx0, 0.9, CAUSE_Z], [cx0 + 120, 0.9, CAUSE_Z]], 0x7fe0ff);
  // survey scan plane
  const scan = new THREE.Mesh(new THREE.PlaneGeometry(1, 60), new THREE.MeshBasicMaterial({ color: new THREE.Color(0x7fe0ff).multiplyScalar(1.6), transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }));
  scan.position.set(0, 2, CAUSE_Z); scan.rotation.y = 0; G.add(scan);

  return { G, terrain, water, uT, trees, reeds, cows: [cows, cows2], dig, boneMeshes, spread, patch, patchLine, find, hum, walker, posts, stones, causeLine, scan, cx0 };
}

// ------------------------------------------------------------------ people: armies, ghosts, horses, arrows
export function buildPeople(scene) {
  const G = new THREE.Group(); scene.add(G);
  const kinds = ['spear', 'club', 'bow', 'spear'];
  const make = (n, seed) => kinds.map((k, j) => { const im = new THREE.InstancedMesh(A.warrior(k, seed + j), A.mat.vcol, n); im.castShadow = true; im.count = 0; G.add(im); return im; });
  const armyA = make(70, 10), armyB = make(70, 30);
  const riders = new THREE.InstancedMesh(A.horse(true), A.mat.vcol, 5); riders.castShadow = true; riders.count = 0; G.add(riders);
  const ghostMat = new THREE.MeshStandardMaterial({ color: 0xe9dcc4, emissive: 0x8a7a5a, emissiveIntensity: 0.4, roughness: 0.6, transparent: true, opacity: 0.0, depthWrite: false });
  const ghosts = new THREE.InstancedMesh(A.ghostFigure(), ghostMat, 1200); ghosts.count = 0; G.add(ghosts);
  const arrowGeo = (() => { const g = new THREE.CylinderGeometry(0.008, 0.008, 0.8, 4); g.rotateX(Math.PI / 2); return g; })();
  const arrows = new THREE.InstancedMesh(arrowGeo, new THREE.MeshBasicMaterial({ color: 0x2a1e14 }), 90); arrows.count = 0; G.add(arrows);
  [...armyA, ...armyB, riders, ghosts, arrows].forEach((m) => { m.frustumCulled = false; });
  return { G, armyA, armyB, riders, ghosts, ghostMat, arrows };
}

// ------------------------------------------------------------------ the studio (examination space)
export const STUDIO_Y = -2000;
export const SX = { skull: 0, grave: 40, weapons: 80, kit: 120, arrows: 160, dna: 200, block: 240, count: 340, grid: 300 };
export function buildStudio(scene) {
  const G = new THREE.Group(); G.position.y = STUDIO_Y; scene.add(G);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(700, 200), new THREE.MeshStandardMaterial({ color: 0x17120e, roughness: 0.95 })); floor.rotation.x = -Math.PI / 2; floor.position.x = 150; floor.receiveShadow = true; G.add(floor);
  const plinth = (x, w = 1.6, d = 1.2, hgt = 0.9, color = 0x2a211a) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, hgt, d), new THREE.MeshStandardMaterial({ color, roughness: 0.8 })); m.position.set(x, hgt / 2, 0); m.receiveShadow = true; m.castShadow = true; G.add(m); return hgt; };
  const out = { G };
  // 1. skulls: one with a bronze arrowhead embedded, one with a blunt-force fracture, one with a healed old injury
  {
    const top = plinth(SX.skull, 2.4, 1.2), M = A.mat.boneV, SG = [A.skullGeometry(), A.skullGeometry({ crack: true }), A.skullGeometry({ dent: true })];
    let sgI = 0; const mk = (x, ry) => { const m = new THREE.Mesh(SG[sgI++], M); m.position.set(SX.skull + x, top + 0.02, 0); m.rotation.y = ry; m.castShadow = true; G.add(m); return m; };
    out.skullA = mk(0, 0.0); out.skullB = mk(-0.7, 0.5); out.skullC = mk(0.7, -0.5);
    const ah = new THREE.Mesh(A.bronzeArrowhead(1.1), A.mat.bronzeOld); ah.position.set(0.052, 0.142, 0.062); ah.rotation.set(0.5, 0.6, 2.3); out.skullA.add(ah); out.skullArrow = ah;
    // fracture lines (dark) on skull B, healed depression (lighter ring) on skull C
    out.skullTop = top;
  }
  // 2. a cemetery burial (laid out, with grave goods) versus the Tollense jumble
  {
    const base = (x, color) => { const m = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.5, 1.4), new THREE.MeshStandardMaterial({ color, roughness: 1 })); m.position.set(x, 0.25, 0); m.receiveShadow = true; G.add(m); };
    base(SX.grave - 1.6, 0x5a4a36); base(SX.grave + 1.6, 0x3a2c1e);
    const gx = SX.grave - 1.6, y = 0.52, B = A.mat.bone;
    const add = (geo, m, p, r = [0, 0, 0], s = 1) => { const o = new THREE.Mesh(geo, m); o.position.set(...p); o.rotation.set(...r); o.scale.setScalar(s); o.castShadow = true; G.add(o); return o; };
    add(A.skullLow(), A.mat.vcol, [gx - 0.95, y + 0.04, 0], [0, -Math.PI / 2, Math.PI / 2 * 0], 1);
    add(new THREE.CylinderGeometry(0.11, 0.1, 0.55, 8), B, [gx - 0.45, y + 0.05, 0], [0, 0, Math.PI / 2], 1).scale.set(1, 1, 0.5);
    for (const sz of [-1, 1]) { add(A.longBone(), B, [gx + 0.2, y + 0.03, sz * 0.1], [0, 0, 0]); add(A.longBone(), B, [gx + 0.62, y + 0.03, sz * 0.09], [0, 0, 0]);
      add(A.longBone(), B, [gx - 0.45, y + 0.03, sz * 0.24], [0, 0.08 * sz, 0], 0.75); }
    out.pots = [add(new THREE.CylinderGeometry(0.09, 0.06, 0.16, 12), new THREE.MeshStandardMaterial({ color: 0x8a5a3a, roughness: 0.8 }), [gx - 0.9, y + 0.08, 0.42]),
      add(new THREE.TorusGeometry(0.05, 0.008, 6, 18), A.mat.bronze, [gx - 0.3, y + 0.01, 0.32], [Math.PI / 2, 0, 0]),
      add(new THREE.BoxGeometry(0.05, 0.02, 0.18), A.mat.bronze, [gx + 0.1, y + 0.01, -0.38])];
    const jx = SX.grave + 1.6, rj = rng(41);
    for (let i = 0; i < 46; i++) add(i % 9 === 0 ? A.skullLow() : A.longBone(), i % 9 === 0 ? A.mat.vcol : B, [jx + (rj() - 0.5) * 2.1, y + rj() * 0.1, (rj() - 0.5) * 1.0], [rj(), rj() * 6, rj() * 0.5], 0.9);
  }
  // 3. the weapons table
  {
    const top = plinth(SX.weapons, 5.2, 1.6, 0.8, 0x2a211a), y = top + 0.02, add = (g, m, p, r) => { const o = new THREE.Mesh(g, m); o.position.set(SX.weapons + p[0], y + p[1], p[2]); o.rotation.set(...r); o.castShadow = true; G.add(o); return o; };
    const sp = A.spear();
    out.wSpear = [add(sp.wood, A.mat.wood, [-1.0, 0.03, -0.5], [0, 0, -Math.PI / 2]), add(sp.bronze, A.mat.bronze, [-1.0, 0.03, -0.5], [0, 0, -Math.PI / 2])];
    const kn = A.knife(); out.wKnife = [add(kn.bronze, A.mat.bronze, [-1.85, 0.01, 0.2], [-Math.PI / 2, 0, 0]), add(kn.wood, A.mat.wood, [-1.85, 0.01, 0.2], [-Math.PI / 2, 0, 0])];
    out.wAsh = add(A.ashClub(), A.mat.vcol, [-0.9, 0.04, 0.15], [0, 0, -Math.PI / 2]);
    out.wHammer = add(A.hammerClub(), A.mat.vcol, [-0.8, 0.05, 0.55], [0, 0, -Math.PI / 2]);
    out.wBronze = [0, 1, 2].map((i) => add(A.bronzeArrowhead(2), A.mat.bronze, [0.35 + i * 0.12, 0.004, -0.1], [-Math.PI / 2, 0, 0.2 - i * 0.2]));
    out.wFlint = [0, 1].map((i) => add(A.flintArrowhead(2), A.mat.flint, [0.4 + i * 0.12, 0.004, 0.2], [-Math.PI / 2, 0, -0.1 + i * 0.3]));
    out.wCutBone = add(A.longBone(), A.mat.bone, [1.25, 0.03, 0.15], [0, 0.4, 0]);
    const cut = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.035, 0.03), new THREE.MeshBasicMaterial({ color: 0x1a0f08 })); cut.position.set(0.05, 0.012, 0); out.wCutBone.add(cut);
    out.wHorse = new THREE.Mesh(A.horse(false), A.mat.vcol); out.wHorse.scale.setScalar(0.32); out.wHorse.position.set(SX.weapons + 2.05, y, 0.0); out.wHorse.rotation.y = -0.6; out.wHorse.castShadow = true; G.add(out.wHorse);
    out.weaponsTop = y;
  }
  // 4. the toolkit: 31 bronze objects from a bag or box
  {
    const top = plinth(SX.kit, 2.2, 1.4, 0.8), y = top + 0.01, items = [];
    const bag = new THREE.Mesh(new THREE.SphereGeometry(0.16, 18, 12), new THREE.MeshStandardMaterial({ color: A.C.leather, roughness: 0.9 })); bag.scale.set(1.2, 0.55, 1); bag.position.set(SX.kit - 0.55, y + 0.06, -0.1); bag.castShadow = true; G.add(bag); out.bag = bag;
    const put = (g, m, target, r = [-Math.PI / 2, 0, 0]) => { const o = new THREE.Mesh(g, m); o.castShadow = true; G.add(o); items.push({ o, target: [SX.kit + target[0], y + target[1], target[2]], r }); return o; };
    put(A.chisel(), A.mat.bronze, [0.0, 0.005, -0.3]);                                 // chisel
    const aw = A.awl(); const awlG = new THREE.Group(); awlG.add(new THREE.Mesh(aw.bronze, A.mat.bronze)); const bh = new THREE.Mesh(aw.birch, new THREE.MeshStandardMaterial({ color: A.C.birch, roughness: 0.8 })); awlG.add(bh);
    G.add(awlG); items.push({ o: awlG, target: [SX.kit + 0.22, y + 0.01, -0.3], r: [-Math.PI / 2, 0, 0.0] });
    const kn = A.knife(); const kg = new THREE.Group(); kg.add(new THREE.Mesh(kn.bronze, A.mat.bronze)); kg.add(new THREE.Mesh(kn.wood, A.mat.wood)); G.add(kg);
    items.push({ o: kg, target: [SX.kit + 0.48, y + 0.005, -0.3], r: [-Math.PI / 2, 0, 0] });
    for (let i = 0; i < 3; i++) put(A.cylinderTube(), A.mat.bronze, [0.0 + i * 0.06, 0.008, -0.02], [0, 0, Math.PI / 2]);
    for (let i = 0; i < 25; i++) put(A.scrap(100 + i), A.mat.bronzeOld, [0.25 + (i % 7) * 0.07, 0.003, -0.02 + Math.floor(i / 7) * 0.07]);
    out.kit = items; out.kitY = y;
  }
  // 5. arrowhead study: 54 Tollense arrowheads and 4,700+ comparison points
  {
    const y = 0.02, n54 = new THREE.InstancedMesh(A.bronzeArrowhead(5), A.mat.bronze, 54), M4 = new THREE.Matrix4(), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0));
    for (let i = 0; i < 54; i++) { M4.compose(new THREE.Vector3(SX.arrows - 3.2 + (i % 9) * 0.3, y, -0.8 + Math.floor(i / 9) * 0.32), q, new THREE.Vector3(1, 1, 1)); n54.setMatrixAt(i, M4); }
    n54.castShadow = true; G.add(n54); out.n54 = n54;
    const dots = new THREE.InstancedMesh(new THREE.CircleGeometry(0.028, 8), new THREE.MeshBasicMaterial({ color: 0xbfae8e }), 4700), qd = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0));
    for (let i = 0; i < 4700; i++) { M4.compose(new THREE.Vector3(SX.arrows + 0.4 + (i % 94) * 0.075, 0.01, -1.9 + Math.floor(i / 94) * 0.075), qd, new THREE.Vector3(1, 1, 1)); dots.setMatrixAt(i, M4); }
    G.add(dots); out.dots = dots;
  }
  // 6. isotopes and DNA: a tooth, 14 individuals, a double helix
  {
    const top = plinth(SX.dna - 1.2, 1.0, 1.0, 0.9);
    const tooth = new THREE.Group(), enamel = new THREE.MeshStandardMaterial({ color: 0xc9b48e, roughness: 0.35 });
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.045, 0.06, 24), enamel); tooth.add(crown);
    for (const [cx, cz] of [[-0.024, -0.022], [0.024, -0.022], [-0.024, 0.022], [0.024, 0.022]]) { const cu = new THREE.Mesh(new THREE.SphereGeometry(0.026, 14, 10), enamel); cu.scale.set(1, 0.7, 1); cu.position.set(cx, 0.03, cz); tooth.add(cu); }
    for (const sx of [-1, 1]) { const rt = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.11, 10), new THREE.MeshStandardMaterial({ color: 0xa88e68, roughness: 0.6 })); rt.rotation.x = Math.PI; rt.position.set(sx * 0.024, -0.085, 0); tooth.add(rt); }
    tooth.position.set(SX.dna - 1.2, top + 0.15, 0); tooth.scale.setScalar(1.6); G.add(tooth); out.tooth = tooth;
    const helix = new THREE.Group(), hs = new THREE.SphereGeometry(0.03, 8, 6), hm1 = new THREE.MeshStandardMaterial({ color: 0xffc040, emissive: 0x6a4a10 }), hm2 = new THREE.MeshStandardMaterial({ color: 0x7fd0e0, emissive: 0x1a4a55 });
    for (let i = 0; i < 60; i++) { const a = i * 0.42, yy = i * 0.04; for (const [s, m] of [[0, hm1], [Math.PI, hm2]]) { const o = new THREE.Mesh(hs, m); o.position.set(Math.cos(a + s) * 0.22, yy, Math.sin(a + s) * 0.22); helix.add(o); } }
    helix.position.set(SX.dna + 1.4, 0.2, -0.4); G.add(helix); out.helix = helix;
    const tok = new THREE.InstancedMesh(A.ghostFigure(), new THREE.MeshStandardMaterial({ color: 0xd8c8a8, roughness: 0.6 }), 14); const M4 = new THREE.Matrix4();
    for (let i = 0; i < 14; i++) { M4.compose(new THREE.Vector3(SX.dna - 1.3 + i * 0.2, 0, 1.0), new THREE.Quaternion(), new THREE.Vector3(0.12, 0.12, 0.12)); tok.setMatrixAt(i, M4); }
    tok.instanceColor = null; G.add(tok); out.tokens = tok;
    const women = new THREE.InstancedMesh(A.ghostFigure(), new THREE.MeshStandardMaterial({ color: 0xffc040, emissive: 0x5a3a08, roughness: 0.6, transparent: true, opacity: 0 }), 2);
    for (let i = 0; i < 2; i++) { M4.compose(new THREE.Vector3(SX.dna - 1.3 + (i ? 11 : 4) * 0.2, 0.0, 1.0), new THREE.Quaternion(), new THREE.Vector3(0.125, 0.125, 0.125)); women.setMatrixAt(i, M4); }
    G.add(women); out.women = women;
  }
  // 7. cut-away block of the riverbank: peat over the bones, the river channel
  {
    const bx = SX.block, B = new THREE.Group(); B.position.set(bx, 0, 0); G.add(B);
    const layer = (y0, y1, color, w = 8, d = 4) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, y1 - y0, d), new THREE.MeshStandardMaterial({ color, roughness: 1 })); m.position.y = (y0 + y1) / 2; m.receiveShadow = true; m.castShadow = true; B.add(m); return m; };
    layer(0, 0.8, 0x6d6450); out.peatLayer = layer(0.8, 1.8, A.C.peat); out.grassLayer = layer(1.8, 1.9, 0x6f7f3e);
    const chan = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.6, 4.02), new THREE.MeshStandardMaterial({ color: 0x3d4a3e, roughness: 0.15, transparent: true, opacity: 0.85 })); chan.position.set(2.4, 1.62, 0); B.add(chan); out.chan = chan;
    const rbb = rng(77), bl = new THREE.InstancedMesh(A.longBone(), A.mat.bone, 120), M4 = new THREE.Matrix4();
    for (let i = 0; i < 120; i++) { M4.compose(new THREE.Vector3((rbb() - 0.5) * 6.5, 0.78 + rbb() * 0.12, (rbb() - 0.5) * 3.6), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rbb() * 6, 0)), new THREE.Vector3(1, 1, 1)); bl.setMatrixAt(i, M4); }
    B.add(bl); out.blockBones = bl; out.block = B;
    const drift = new THREE.InstancedMesh((() => { const g = A.ghostFigure(); g.rotateX(-Math.PI / 2); return g; })(), new THREE.MeshStandardMaterial({ color: 0xd8c8a8, roughness: 0.7, transparent: true, opacity: 0 }), 8); drift.count = 8; drift.frustumCulled = false; B.add(drift); out.drift = drift;
  }
  // 8. the counting field: up to 5,000 small figures
  {
    const field = new THREE.InstancedMesh(A.ghostFigure(), new THREE.MeshStandardMaterial({ color: 0xcdbb98, roughness: 0.7 }), 5000), M4 = new THREE.Matrix4(), rf = rng(3);
    const cells = []; for (let r_ = 0; r_ < 60; r_++) for (let c_ = 0; c_ < 100; c_++) cells.push([c_ - 49.5, r_ - 29.5]);
    cells.sort((a, b) => Math.hypot(a[0], a[1] * 1.4) - Math.hypot(b[0], b[1] * 1.4));   // the crowd grows outward from the centre
    for (let i = 0; i < 5000; i++) { const [cx, cz] = cells[i]; M4.compose(new THREE.Vector3(SX.count + cx * 0.6 + (rf() - 0.5) * 0.25, 0, cz * 0.6 + (rf() - 0.5) * 0.25), new THREE.Quaternion(), new THREE.Vector3(0.3, 0.3, 0.3)); field.setMatrixAt(i, M4); }
    field.count = 0; field.frustumCulled = false; G.add(field); out.field = field;
  }
  return out;
}

// ------------------------------------------------------------------ the map table
export const MAP_Y = -4000;
export function buildMap(scene) {
  const G = new THREE.Group(); G.position.y = MAP_Y; scene.add(G);
  const W = 60, Hh = W * MAPINFO.h / MAPINFO.w;
  let texDone; const texReady = new Promise((r) => { texDone = r; });
  const tex = new THREE.TextureLoader().load('./tex/map.jpg', () => texDone(), undefined, () => texDone()); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(W, Hh), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.92 })); plane.rotation.x = -Math.PI / 2; plane.receiveShadow = true; G.add(plane);
  const P = (lon, lat) => [((lon - MAPINFO.lon0) / (MAPINFO.lon1 - MAPINFO.lon0) - 0.5) * W, 0, ((MAPINFO.lat1 - lat) / (MAPINFO.lat1 - MAPINFO.lat0) - 0.5) * Hh];
  const pin = (lon, lat, color = 0xffc040) => { const g = new THREE.Group(); const [x, , z] = P(lon, lat); g.position.set(x, 0, z);
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 10), new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.6 })); s.position.y = 0.25; g.add(s);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.35, 0.45, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(1.5), transparent: true, opacity: 0.8, side: THREE.DoubleSide })); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.03; g.add(ring);
    g.scale.setScalar(0.0001); G.add(g); return g; };
  const PL = {
    tollense: [13.28, 53.63], berlin: [13.40, 52.52], bavaria: [11.6, 48.6], moravia: [16.9, 49.3], egypt: [31.25, 30.0], hattusa: [34.62, 40.02], mycenae: [22.76, 37.73],
  };
  const pins = { tollense: pin(...PL.tollense, 0xff5a3a), berlin: pin(...PL.berlin, 0xd8d0c0), bavaria: pin(...PL.bavaria), moravia: pin(...PL.moravia), egypt: pin(...PL.egypt, 0x7fd0e0), hattusa: pin(...PL.hattusa, 0x7fd0e0), mycenae: pin(...PL.mycenae, 0x7fd0e0) };
  // routes from the south: animated tubes (drawRange grows)
  const route = (a, b, bend) => { const [ax, , az] = P(...a), [bx, , bz] = P(...b), mx = (ax + bx) / 2 + bend, mz = (az + bz) / 2;
    const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(ax, 0.3, az), new THREE.Vector3(mx, 2.2, mz), new THREE.Vector3(bx, 0.3, bz));
    const g = new THREE.TubeGeometry(curve, 80, 0.09, 8, false); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(0xff6a3a).multiplyScalar(1.8) })); g.setDrawRange(0, 0); G.add(m); return m; };
  const routes = [route(PL.bavaria, PL.tollense, -1.5), route(PL.moravia, PL.tollense, 1.2)];
  // the "no writing" north: a dark veil over northern Europe
  const veil = new THREE.Mesh(new THREE.PlaneGeometry(W, Hh * 0.42), new THREE.MeshBasicMaterial({ color: 0x0c0806, transparent: true, opacity: 0, depthWrite: false })); veil.rotation.x = -Math.PI / 2; veil.position.set(0, 0.05, -Hh * 0.29); G.add(veil);
  // the written kingdoms of the south: glowing rings
  const glowRing = (lon, lat, r) => { const [x, , z] = P(lon, lat); const m = new THREE.Mesh(new THREE.RingGeometry(r * 0.92, r, 64), new THREE.MeshBasicMaterial({ color: new THREE.Color(0x7fd0e0).multiplyScalar(1.6), transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.06, z); G.add(m); return m; };
  const kingdoms = { egypt: glowRing(31.0, 29.6, 2.6), hittite: glowRing(34.0, 39.5, 3.0), mycenae: glowRing(22.8, 37.9, 1.8) };
  return { G, P, PL, pins, routes, veil, kingdoms, W, H: Hh, texReady };
}
