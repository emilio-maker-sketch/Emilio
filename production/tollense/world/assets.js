// Procedural assets for the Tollense film. Everything is built from primitives (no downloads, no generated meshes).
// Scale: 1 unit = 1 metre. Bones are peat-stained brown, as the Tollense finds are.
import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng } from './lib/math.js';

export const C = {
  bone: 0x7d6448, boneLight: 0xb8976a, boneDark: 0x5b4128, bronze: 0xb07a3a, bronzeDark: 0x6e4a22, flint: 0x5e5a54,
  wool: 0xb9a586, woolDark: 0x7d6a52, skin: 0xc79a78, hair: 0x4a3626, wood: 0x7a5a38, ash: 0xa98a5e, birch: 0xe6dfcf,
  leather: 0x5e4129, peat: 0x2e2218, mud: 0x4a3a2a, sand: 0x9b8a6a,
};

// --- merging helper: unify attributes so mergeGeometries accepts mixed primitives; optional vertex colour per part
export function merge(parts) {
  const gs = parts.map(([g, color]) => {
    let x = g.index ? g.toNonIndexed() : g.clone();
    for (const k of Object.keys(x.attributes)) if (k !== 'position' && k !== 'normal' && !(k === 'color' && color === undefined)) x.deleteAttribute(k);
    if (!x.attributes.normal) x.computeVertexNormals();
    if (color !== undefined) {
      const c = new THREE.Color(color), n = x.attributes.position.count, a = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; }
      x.setAttribute('color', new THREE.BufferAttribute(a, 3));
    }
    return x;
  });
  return mergeGeometries(gs, false);
}
const T = (g, { p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1] } = {}) => {
  const m = new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new THREE.Vector3(...s));
  return g.applyMatrix4(m);
};
const cyl = (r0, r1, h, n = 10) => new THREE.CylinderGeometry(r0, r1, h, n, 1);
const sph = (r, w = 12, h = 8) => new THREE.SphereGeometry(r, w, h);

// --- materials
export const mat = {
  bone: new THREE.MeshStandardMaterial({ color: C.bone, roughness: 0.78, metalness: 0 }),
  boneV: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8 }),
  bronze: new THREE.MeshStandardMaterial({ color: C.bronze, roughness: 0.38, metalness: 0.85 }),
  bronzeOld: new THREE.MeshStandardMaterial({ color: 0x8a6a3a, roughness: 0.55, metalness: 0.6 }),
  flint: new THREE.MeshStandardMaterial({ color: C.flint, roughness: 0.55, metalness: 0, flatShading: true }),
  wood: new THREE.MeshStandardMaterial({ color: C.wood, roughness: 0.85 }),
  vcol: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 }),
  dark: new THREE.MeshStandardMaterial({ color: 0x1a120b, roughness: 1 }),
};

// --- skull: one sculpted mesh (deformed sphere) with real concave eye sockets and nasal opening, vertex-coloured
// sutures and teeth, plus a separate mandible. opts.crack: fracture lines; opts.dent: healed depression.
export function skullGeometry(opts = {}) {
  const g = new THREE.SphereGeometry(1, 120, 90), p = g.attributes.position, n = p.count, col = new Float32Array(n * 3);
  const base = new THREE.Color(0x6a5034), dark = new THREE.Color(0x1a110a), tooth = new THREE.Color(0xa8946c), light = new THREE.Color(0x86694a), c = new THREE.Color();
  const dirs = { oL: new THREE.Vector3(-0.44, 0.1, 0.9).normalize(), oR: new THREE.Vector3(0.44, 0.1, 0.9).normalize(), nas: new THREE.Vector3(0, -0.36, 0.93).normalize(),
    dent: new THREE.Vector3(-0.55, 0.62, 0.55).normalize(), crack: new THREE.Vector3(0.35, 0.75, 0.2).normalize() };
  const v = new THREE.Vector3(), q = new THREE.Vector3();
  const sst = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let i = 0; i < n; i++) {
    v.fromBufferAttribute(p, i);
    const { x, y, z } = v;
    // cranium: long ellipsoid; the face narrower and lower at the front
    let px = x * 0.071, py = y * 0.078, pz = z * 0.097;
    const face = sst(-0.05, -0.55, y) * sst(0.15, 0.75, z);
    px *= 1 - 0.26 * face; py -= face * 0.012; pz += face * 0.012;
    if (y < -0.35) py = -0.35 * 0.078 + (py + 0.35 * 0.078) * (0.55 + 0.45 * face);         // flatter base behind the face
    const brow = Math.exp(-((y - 0.16) ** 2) / 0.006) * sst(0.6, 0.9, z) * 0.005; pz += brow;  // brow ridge
    const zyg = Math.exp(-((y + 0.1) ** 2) / 0.01) * sst(0.55, 0.85, Math.abs(x)) * sst(-0.2, 0.4, z) * 0.006; px += Math.sign(x) * zyg; // cheekbones
    let darkK = 0, depth = 0;
    for (const o of [dirs.oL, dirs.oR]) { const a = Math.acos(Math.min(1, v.dot(o))); if (a < 0.27) { const k = 1 - (a / 0.27) ** 2; depth = Math.max(depth, 0.015 * k); darkK = Math.max(darkK, sst(0.15, 0.6, k)); } }
    { q.copy(v).sub(dirs.nas); const a = Math.hypot(q.x * 2.6, q.y * 1.1, q.z); if (a < 0.17) { const k = 1 - (a / 0.17) ** 2; depth = Math.max(depth, 0.009 * k); darkK = Math.max(darkK, sst(0.1, 0.55, k)); } }
    const len = Math.hypot(px, py, pz), s = (len - depth) / len; px *= s; py *= s; pz *= s;
    c.copy(base).lerp(light, 0.25 * Math.max(0, y));
    // teeth row (upper jaw) at the lower front
    const ang = Math.atan2(x, z), teethBand = Math.exp(-((y + 0.62) ** 2) / 0.004) * sst(0.45, 0.8, z);
    if (teethBand > 0.05) { c.lerp(tooth, teethBand); if (Math.abs(Math.sin(ang * 26)) < 0.18) c.lerp(dark, teethBand * 0.8); }
    // sagittal and coronal sutures
    if (Math.abs(x + 0.02 * Math.sin(z * 60)) < 0.012 && y > 0.45) c.lerp(dark, 0.55);
    if (Math.abs(z - 0.32 + 0.02 * Math.sin(x * 55)) < 0.012 && y > 0.4) c.lerp(dark, 0.5);
    if (opts.crack) { const a = Math.acos(Math.min(1, v.dot(dirs.crack))); const wig = Math.abs(Math.sin(Math.atan2(v.z - dirs.crack.z, v.x - dirs.crack.x) * 3)); if (a < 0.42 && Math.abs(a - 0.2 - 0.06 * wig) < 0.018) { c.lerp(dark, 0.95); const k = 0.997; px *= k; py *= k; pz *= k; }
      if (a < 0.22) { const k = 1 - 0.05 * (1 - a / 0.22); px *= k; py *= k; pz *= k; } }
    if (opts.dent) { const a = Math.acos(Math.min(1, v.dot(dirs.dent))); if (a < 0.24) { const k = 1 - 0.04 * (1 - (a / 0.24) ** 2); px *= k; py *= k; pz *= k; c.lerp(light, 0.5 * (1 - a / 0.24)); } }
    c.lerp(dark, darkK);
    p.setXYZ(i, px, py + 0.09, pz);
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.deleteAttribute('uv'); g.computeVertexNormals();
  // mandible: a U-shaped arc with two rising branches and a few lower teeth
  const parts = [[g]];
  const jaw = new THREE.Shape(); jaw.absarc(0, 0, 0.043, 0, Math.PI, false); jaw.absarc(0, 0, 0.034, Math.PI, 0, true);
  const jg = new THREE.ExtrudeGeometry(jaw, { depth: 0.02, bevelEnabled: true, bevelThickness: 0.003, bevelSize: 0.003, bevelSegments: 2, curveSegments: 24 }); jg.deleteAttribute('uv');
  jg.rotateX(Math.PI / 2); jg.scale(1.0, 1, 1.25);                     // U opening to the back, lying flat
  parts.push([T(jg, { p: [0, 0.022, 0.028] }), 0x6a5034]);
  for (const sx of [-1, 1]) parts.push([T(new THREE.BoxGeometry(0.008, 0.05, 0.02), { p: [sx * 0.041, 0.036, 0.024], r: [0.2, 0, 0] }), 0x6a5034]);  // rising branches
  parts.push([T(new THREE.SphereGeometry(0.012, 12, 8), { p: [0, 0.01, 0.08], s: [1.3, 0.8, 0.8] }), 0x6a5034]);                                    // chin
  for (let k = 0; k < 10; k++) { const a = (k - 4.5) / 4.5 * 1.15; parts.push([T(new THREE.BoxGeometry(0.0045, 0.006, 0.004), { p: [Math.sin(a) * 0.0385, 0.0245, 0.028 + Math.cos(a) * 0.0385 * 1.25], r: [0, a, 0] }), 0x9c8862]);
    parts.push([T(new THREE.BoxGeometry(0.005, 0.007, 0.004), { p: [Math.sin(a) * 0.0385, 0.031, 0.03 + Math.cos(a) * 0.0385 * 1.25], r: [0, a, 0] }), 0xa8946c]); }
  return merge(parts);
}
// a simpler skull for instancing in piles
export function skullLow() {
  const g = new THREE.SphereGeometry(0.1, 14, 10); g.scale(0.74, 0.8, 1); g.translate(0, 0.03, 0);
  return merge([[g, C.bone], [T(sph(0.018, 6, 4), { p: [0.032, 0.035, 0.088] }), 0x24180e], [T(sph(0.018, 6, 4), { p: [-0.032, 0.035, 0.088] }), 0x24180e],
    [T(sph(0.03, 8, 6), { p: [0, -0.02, 0.085], s: [1.2, 0.7, 0.7] }), C.bone]]);
}

// --- humerus (upper arm bone), about 0.32 m long, lying along +x
export function humerusGeometry() {
  const prof = [];
  const L = 0.30;
  for (let i = 0; i <= 24; i++) {
    const u = i / 24, y = u * L;
    const r = 0.0105 + 0.006 * Math.pow(Math.abs(u - 0.5) * 2, 3) + (u > 0.85 ? (u - 0.85) * 0.09 : 0) + (u < 0.12 ? (0.12 - u) * 0.08 : 0);
    prof.push(new THREE.Vector2(r, y));
  }
  const shaft = new THREE.LatheGeometry(prof, 16);
  const head = T(sph(0.024, 18, 12), { p: [0.012, L + 0.008, 0.006] });                 // humeral head
  const tub = T(sph(0.014, 12, 8), { p: [-0.014, L - 0.006, 0] });                       // greater tubercle
  const distal = T(sph(0.03, 18, 10), { p: [0, 0.004, 0], s: [1.45, 0.42, 0.62] });     // flattened elbow end
  const cond = T(cyl(0.011, 0.011, 0.04, 14), { p: [0, -0.008, 0.004], r: [0, 0, Math.PI / 2] });
  const g = merge([[shaft], [head], [tub], [distal], [cond]]);
  g.rotateZ(-Math.PI / 2); g.translate(-L / 2, 0, 0);
  return g;
}
// generic long bone (femur/tibia-like) for piles, 0.4 m along +x
export function longBone() {
  const L = 0.4;
  const g = merge([[cyl(0.013, 0.012, L, 8)], [T(sph(0.024, 8, 6), { p: [0, L / 2, 0], s: [1.3, 0.8, 1] })], [T(sph(0.026, 8, 6), { p: [0, -L / 2, 0], s: [1.5, 0.7, 1] })]]);
  g.rotateZ(Math.PI / 2); return g;
}
export function ribBone() { const g = new THREE.TorusGeometry(0.11, 0.006, 5, 14, Math.PI * 0.8); return merge([[g]]); }
export function smallBone() { return merge([[T(new THREE.BoxGeometry(0.05, 0.03, 0.04), {})]]); }

// --- arrowheads
export function bronzeArrowhead(scale = 1) { // barbed bronze arrowhead with tang, about 3.5 cm
  const s = new THREE.Shape();
  s.moveTo(0, 0.035); s.lineTo(0.009, 0.006); s.lineTo(0.011, -0.004); s.lineTo(0.004, 0.002); s.lineTo(0.0025, -0.012);
  s.lineTo(-0.0025, -0.012); s.lineTo(-0.004, 0.002); s.lineTo(-0.011, -0.004); s.lineTo(-0.009, 0.006); s.lineTo(0, 0.035);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.0016, bevelEnabled: true, bevelThickness: 0.0008, bevelSize: 0.0006, bevelSegments: 1 });
  g.translate(0, 0, -0.0008); g.scale(scale, scale, scale); return g;
}
export function flintArrowhead(scale = 1) { // triangular flint point, about 3 cm
  const s = new THREE.Shape();
  s.moveTo(0, 0.03); s.lineTo(0.01, -0.002); s.lineTo(0.004, 0.001); s.lineTo(0, -0.004); s.lineTo(-0.004, 0.001); s.lineTo(-0.01, -0.002); s.lineTo(0, 0.03);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.002, bevelEnabled: true, bevelThickness: 0.0012, bevelSize: 0.0012, bevelSegments: 1 });
  g.translate(0, 0, -0.001); g.scale(scale, scale, scale); return g;
}

// --- weapons and tools
export function ashClub() { // long club carved from ash, about 0.73 m, along +y
  const prof = []; for (let i = 0; i <= 20; i++) { const u = i / 20; prof.push(new THREE.Vector2(0.016 + 0.022 * Math.pow(u, 2.2), u * 0.73)); }
  return merge([[new THREE.LatheGeometry(prof, 14), C.ash]]);
}
export function hammerClub() { // hammer-shaped club of blackthorn (sloe)
  return merge([[T(cyl(0.017, 0.019, 0.62, 12), { p: [0, 0.31, 0] }), 0x5a3e28], [T(cyl(0.045, 0.045, 0.2, 14), { p: [0, 0.64, 0], r: [0, 0, Math.PI / 2] }), 0x4d3422]]);
}
export function spear() { // ash shaft with leaf-shaped bronze head; returns {wood, bronze}
  const head = new THREE.Shape(); head.moveTo(0, 0.2); head.quadraticCurveTo(0.03, 0.06, 0.008, 0); head.lineTo(-0.008, 0); head.quadraticCurveTo(-0.03, 0.06, 0, 0.2);
  const hg = new THREE.ExtrudeGeometry(head, { depth: 0.004, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 1 }); hg.translate(0, 1.9, -0.002);
  return { wood: T(cyl(0.012, 0.014, 1.9, 8), { p: [0, 0.95, 0] }), bronze: merge([[hg], [T(cyl(0.012, 0.009, 0.1, 8), { p: [0, 1.88, 0] })]]) };
}
export function knife() {
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(0.16, 0.004); s.quadraticCurveTo(0.12, 0.022, 0, 0.018); s.lineTo(0, 0);
  const b = new THREE.ExtrudeGeometry(s, { depth: 0.002, bevelEnabled: true, bevelThickness: 0.001, bevelSize: 0.001, bevelSegments: 1 });
  return { bronze: b, wood: T(cyl(0.009, 0.009, 0.09, 8), { p: [-0.045, 0.01, 0], r: [0, 0, Math.PI / 2] }) };
}
export function chisel() { return merge([[T(new THREE.BoxGeometry(0.012, 0.11, 0.008), { p: [0, 0.055, 0] })], [T(new THREE.BoxGeometry(0.018, 0.02, 0.004), { p: [0, 0.115, 0] })]]); }
export function awl() { return { bronze: T(new THREE.ConeGeometry(0.003, 0.07, 6), { p: [0, -0.035, 0], r: [Math.PI, 0, 0] }), birch: T(cyl(0.008, 0.009, 0.07, 10), { p: [0, 0.035, 0] }) }; }
export function cylinderTube() { return T(new THREE.CylinderGeometry(0.007, 0.007, 0.03, 14, 1, true), {}); }
export function scrap(seed) {
  const r = rng(seed), s = new THREE.Shape(), n = 5 + Math.floor(r() * 3);
  for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, rr = 0.006 + r() * 0.012; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * rr, Math.sin(a) * rr); }
  return new THREE.ExtrudeGeometry(s, { depth: 0.002, bevelEnabled: false });
}

// --- people (figurine style: a museum-diorama reconstruction, not a portrait of anyone)
// Bronze Age dress kept plain: undyed or earth-coloured wool tunic, cloak, bare head. No helmets, no armour.
export function warrior(kind = 'spear', seed = 1) {
  const r = rng(seed), tunic = [C.wool, 0x9c8463, 0x8a7a5e, 0xa48f70][Math.floor(r() * 4)], P = [];
  P.push([T(cyl(0.055, 0.05, 0.82, 7), { p: [-0.09, 0.41, 0] }), C.skin], [T(cyl(0.055, 0.05, 0.82, 7), { p: [0.09, 0.41, 0] }), C.skin]);
  P.push([T(cyl(0.18, 0.27, 0.62, 9), { p: [0, 0.98, 0] }), tunic]);                 // tunic skirt
  P.push([T(cyl(0.17, 0.18, 0.42, 9), { p: [0, 1.38, 0] }), tunic]);                 // torso
  P.push([T(cyl(0.2, 0.2, 0.05, 9), { p: [0, 1.1, 0] }), C.leather]);                // belt
  P.push([T(cyl(0.21, 0.24, 0.12, 9), { p: [0, 1.56, -0.01] }), 0x6e5a42]);         // cloak at the shoulders
  P.push([T(sph(0.105, 10, 8), { p: [0, 1.73, 0] }), C.skin]);                        // head
  P.push([T(sph(0.112, 10, 8), { p: [0, 1.76, -0.02], s: [1, 0.95, 1] }), C.hair]);  // hair
  P.push([T(sph(0.06, 8, 6), { p: [0, 1.66, 0.07], s: [1, 1.1, 0.7] }), C.hair]);     // beard
  const arm = (x, rx, rz) => P.push([T(cyl(0.045, 0.04, 0.6, 6), { p: [x, 1.3, 0], r: [rx, 0, rz] }), tunic]);
  if (kind === 'spear') { arm(-0.22, 0, 0.12); arm(0.2, -0.9, -0.15);
    const s = spear(); P.push([T(s.wood, { p: [0.26, 0.55, 0.3], r: [-0.45, 0, 0] }), C.wood], [T(s.bronze, { p: [0.26, 0.55, 0.3], r: [-0.45, 0, 0] }), C.bronze]); }
  else if (kind === 'club') { arm(-0.22, 0, 0.12); arm(0.22, -2.4, -0.2);
    P.push([T(ashClub(), { p: [0.28, 1.55, -0.25], r: [-2.4, 0, 0] }), C.ash]); }
  else if (kind === 'bow') { arm(-0.2, -1.45, 0.05); arm(0.18, -1.45, -0.05);
    P.push([T(new THREE.TorusGeometry(0.55, 0.012, 5, 18, Math.PI * 0.75), { p: [-0.2, 1.45, 0.62], r: [0, Math.PI / 2, Math.PI * 0.62] }), C.wood]); }
  else if (kind === 'walker') { arm(-0.22, 0.2, 0.1); arm(0.22, -0.2, -0.1); }
  return merge(P);
}
// small modern person (the 1996 volunteer) - neutral modern outdoor clothes, no likeness
export function modernWalker() {
  return merge([[T(cyl(0.06, 0.055, 0.85, 7), { p: [-0.09, 0.43, 0] }), 0x3c4a5a], [T(cyl(0.06, 0.055, 0.85, 7), { p: [0.09, 0.43, 0] }), 0x3c4a5a],
    [T(cyl(0.19, 0.21, 0.66, 9), { p: [0, 1.2, 0] }), 0x7b6a3c], [T(sph(0.1, 10, 8), { p: [0, 1.66, 0] }), C.skin], [T(sph(0.106, 10, 8), { p: [0, 1.7, -0.02] }), 0x6b5a48],
    [T(cyl(0.045, 0.04, 0.6, 6), { p: [-0.24, 1.2, 0], r: [0.15, 0, 0.1] }), 0x7b6a3c], [T(cyl(0.045, 0.04, 0.6, 6), { p: [0.24, 1.2, 0], r: [-0.15, 0, -0.1] }), 0x7b6a3c]]);
}
// pale "ghost" figure used for counting the dead (no detail on purpose)
export function ghostFigure() {
  return merge([[T(cyl(0.16, 0.25, 1.45, 8), { p: [0, 0.73, 0] })], [T(sph(0.12, 10, 8), { p: [0, 1.6, 0] })]]);
}
export function horse(rider = false) { // small, stocky Bronze Age horse (about 1.3 m at the withers)
  const H = 0x7a5a3a, D = 0x2e2218, P = [];
  P.push([T(sph(0.5, 12, 8), { p: [0, 1.0, 0], s: [0.55, 0.62, 1.25] }), H]);
  P.push([T(cyl(0.16, 0.24, 0.75, 8), { p: [0, 1.38, 0.55], r: [0.75, 0, 0] }), H]);
  P.push([T(cyl(0.09, 0.15, 0.5, 8), { p: [0, 1.62, 0.95], r: [1.9, 0, 0] }), H]);
  P.push([T(new THREE.BoxGeometry(0.06, 0.32, 0.5), { p: [0, 1.62, 0.5], r: [0.75, 0, 0] }), D]);   // upright mane
  for (const [x, z] of [[-0.17, 0.42], [0.17, 0.42], [-0.17, -0.45], [0.17, -0.45]]) P.push([T(cyl(0.06, 0.045, 0.8, 6), { p: [x, 0.42, z] }), H]);
  P.push([T(cyl(0.05, 0.02, 0.6, 6), { p: [0, 0.95, -0.72], r: [-0.4, 0, 0] }), D]);
  if (rider) {
    const w = warrior('spear', 7); w.translate(0, 0.65, -0.05);
    const pos = w.attributes.position; for (let i = 0; i < pos.count; i++) if (pos.getY(i) < 1.3) { const sx = Math.sign(pos.getX(i)) || 1; pos.setX(i, pos.getX(i) + sx * 0.12); pos.setY(i, 1.3 - (1.3 - pos.getY(i)) * 0.55); }
    w.computeVertexNormals(); P.push([w]);
  }
  return merge(P);
}
export function cow(seed = 1) {
  const r = rng(seed), coat = [0x2b2520, 0x7a4a2a, 0xe8e0d0][Math.floor(r() * 3)], P = [];
  P.push([T(new THREE.BoxGeometry(0.62, 0.62, 1.5), { p: [0, 1.0, 0] }), coat]);
  P.push([T(new THREE.BoxGeometry(0.3, 0.32, 0.45), { p: [0, 1.1, 0.88], r: [0.4, 0, 0] }), coat]);
  for (const [x, z] of [[-0.22, 0.55], [0.22, 0.55], [-0.22, -0.55], [0.22, -0.55]]) P.push([T(cyl(0.07, 0.06, 0.7, 6), { p: [x, 0.35, z] }), coat]);
  return merge(P);
}
// trees: deciduous (oak/alder/birch) and pine
export function treeDeciduous(seed = 1) {
  const r = rng(seed), P = [], green = [0x4d5e2e, 0x56683a, 0x435427][Math.floor(r() * 3)];
  P.push([T(cyl(0.18, 0.3, 4, 6), { p: [0, 2, 0] }), 0x4a3a2a]);
  for (let i = 0; i < 4; i++) { let ic = new THREE.IcosahedronGeometry(1.8 + r() * 0.9, 1); ic.deleteAttribute('uv'); ic.deleteAttribute('normal'); ic = mergeVertices(ic); ic.computeVertexNormals();
    const pp = ic.attributes.position; for (let j = 0; j < pp.count; j++) { const k = 1 + (r() - 0.5) * 0.18; pp.setXYZ(j, pp.getX(j) * k, pp.getY(j) * k, pp.getZ(j) * k); } ic.computeVertexNormals();
    P.push([T(ic, { p: [(r() - 0.5) * 2.2, 4.6 + r() * 2.2, (r() - 0.5) * 2.2] }), green]); }
  return merge(P);
}
export function treePine(seed = 1) {
  const r = rng(seed), P = [[T(cyl(0.14, 0.22, 3, 5), { p: [0, 1.5, 0] }), 0x4a3a2a]];
  for (let i = 0; i < 3; i++) P.push([T(new THREE.ConeGeometry(2.0 - i * 0.5, 3.2, 7), { p: [0, 3.2 + i * 1.6 + r() * 0.3, 0] }), 0x34472a]);
  return merge(P);
}
export function reedClump(seed = 1) {
  const r = rng(seed), P = [];
  for (let i = 0; i < 7; i++) { const h = 1.2 + r() * 0.9; P.push([T(new THREE.ConeGeometry(0.03, h, 3), { p: [(r() - 0.5) * 0.6, h / 2, (r() - 0.5) * 0.6], r: [(r() - 0.5) * 0.25, 0, (r() - 0.5) * 0.25] }), r() < 0.5 ? 0x8a8a4a : 0x9e9058]); }
  return merge(P);
}
