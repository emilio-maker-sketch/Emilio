// Tollense: the whole film as one continuous 3D timeline. update(t) is a pure function of t (seconds).
import { THREE, createStage, installTimeline, ease, seg, keys, rng, clamp01, lerp } from './lib/stage.js';
import { CH, TOTAL } from './cues.js';
import * as W from './world.js';
import * as A from './assets.js';

const stage = createStage({ background: 0x0d0a08, envIntensity: 0.7, fov: 40, bloom: { strength: 0.22, radius: 0.45, threshold: 1.3 } });
const { scene, camera, renderer } = stage;
camera.near = 0.02; camera.far = 1600; camera.updateProjectionMatrix();
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

// ------------------------------------------------------------------ timing helpers (narration-locked)
const S = (c, i) => CH[c].s[i][0], E = (c, i) => CH[c].s[i][1], CT = (c) => CH[c].t0, CE = (c) => CH[c].t0 + CH[c].dur;
const GAPS = CH.map((c, i) => (i ? CE(i - 1) : 0)); // start of the pause before chapter i

// ------------------------------------------------------------------ the world
const V = W.buildValley(scene), P = W.buildPeople(scene), ST = W.buildStudio(scene), MP = W.buildMap(scene);
const SY = W.STUDIO_Y, MY = W.MAP_Y, SX = W.SX, FIND = W.FIND;
const mp = (lon, lat, y = 0) => { const [x, , z] = MP.P(lon, lat); return [x, MY + y, z]; };

// sky dome (valley only)
const skyU = { top: { value: new THREE.Color(0x5d86b8) }, hor: { value: new THREE.Color(0xd9d2bd) }, sun: { value: new THREE.Vector3(-0.5, 0.35, -0.6).normalize() }, glow: { value: new THREE.Color(0xffe2a8) } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
  vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: 'uniform vec3 top, hor, glow; uniform vec3 sun; varying vec3 vD; void main(){ float y = max(vD.y, 0.0); vec3 c = mix(hor, top, pow(y, 0.55)); float s = max(dot(normalize(vD), normalize(sun)), 0.0); c += glow * (pow(s, 24.0) * 0.9 + pow(s, 4.0) * 0.18); if (vD.y < 0.0) c = hor * 0.8; gl_FragColor = vec4(c, 1.0); }',
}));
scene.add(sky);
// environment maps: an outdoor one from the sky, and a neutral room for the studio and the map
const pmrem = new THREE.PMREMGenerator(renderer);
const envSky = (() => { const s2 = new THREE.Scene(); const sk = sky.clone(); s2.add(sk); return pmrem.fromScene(s2, 0.0, 1, 2000).texture; })();
const envRoom = scene.environment;

// lights
const sun = new THREE.DirectionalLight(0xfff0d8, 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xdfe8f0, 0x4a3a28, 0.7); scene.add(hemi);
const rim = new THREE.DirectionalLight(0x9fc4ff, 0); scene.add(rim, rim.target);

// extra valley props: Bronze Age farmsteads (longhouses), divers, finds markers, area outlines
const farms = new THREE.Group(); V.G.add(farms);
{ const rf = rng(61); const wallM = new THREE.MeshStandardMaterial({ color: 0x8a7458, roughness: 0.95 }), roofM = new THREE.MeshStandardMaterial({ color: 0x9a8656, roughness: 1 });
  for (const [x, z, ry] of W.FARMS) {
    let y = Infinity; for (const [dx, dz] of [[-4, -10], [4, -10], [-4, 10], [4, 10], [0, 0]]) y = Math.min(y, W.h(x + dx, z + dz)); y -= 0.3;
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry;
    const w = new THREE.Mesh(new THREE.BoxGeometry(6, 3.2, 18), wallM); w.position.y = 0.7; w.castShadow = true; w.receiveShadow = true; g.add(w);
    const tri = new THREE.Shape(); tri.moveTo(-3.9, 0); tri.lineTo(3.9, 0); tri.lineTo(0, 4.2); tri.lineTo(-3.9, 0);
    const rgeo = new THREE.ExtrudeGeometry(tri, { depth: 19.4, bevelEnabled: false }); rgeo.translate(0, 0, -9.7);
    const rm = new THREE.Mesh(rgeo, roofM); rm.position.y = 2.25; rm.castShadow = true; rm.receiveShadow = true; g.add(rm);
    const door = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.7, 0.1), new THREE.MeshStandardMaterial({ color: 0x2a1e14 })); door.position.set(3.02, 1.15, 0); door.rotation.y = Math.PI / 2; g.add(door);
    for (let k = 0; k < 6; k++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.1, 0.12), wallM); f.position.set(-6 + k * 2.4 + rf(), 0.55, 11); g.add(f); }
    farms.add(g);
  } }
const divers = []; { const dm = new THREE.MeshStandardMaterial({ color: 0x15181c, roughness: 0.5 });
  for (let i = 0; i < 2; i++) { const d = new THREE.Mesh(A.modernWalker(), dm); d.rotation.x = Math.PI / 2; d.position.set(W.xr(19 + i * 5) + (i ? 1 : -1), W.WATER - 0.55, 19 + i * 5); V.G.add(d); divers.push(d); } }
const bubbles = new THREE.InstancedMesh(new THREE.RingGeometry(0.1, 0.14, 20), new THREE.MeshBasicMaterial({ color: 0xe8f0f0, transparent: true, opacity: 0.7, side: THREE.DoubleSide }), 12); V.G.add(bubbles);
const markers = new THREE.InstancedMesh(new THREE.SphereGeometry(0.35, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffc040).multiplyScalar(2) }), 36); V.G.add(markers); markers.frustumCulled = false; bubbles.frustumCulled = false;
{ const rm = rng(8), M4 = new THREE.Matrix4(); for (let i = 0; i < 36; i++) { const z = 30 + rm() * 85, x = W.xr(z) + (rm() < 0.5 ? -1 : 1) * (4 + rm() * 5); M4.makeTranslation(x, W.h(x, z) + 0.4, z); markers.setMatrixAt(i, M4); } markers.count = 0; }
const outline = (x0, z0, x1, z1, color) => { const pts = []; const edge = (ax, az, bx, bz) => { const n = Math.ceil(Math.hypot(bx - ax, bz - az)); for (let i = 0; i < n; i++) { const x = lerp(ax, bx, i / n), z = lerp(az, bz, i / n); pts.push(new THREE.Vector3(x, Math.max(W.h(x, z), W.WATER) + 0.25, z)); } };
  edge(x0, z0, x1, z0); edge(x1, z0, x1, z1); edge(x1, z1, x0, z1); edge(x0, z1, x0, z0); pts.push(pts[0].clone());
  const m = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: new THREE.Color(color).multiplyScalar(2.2), transparent: true, opacity: 0 })); V.G.add(m); return m; };
const area460 = outline(10, 11, 33, 31, 0xffc040), area10x = outline(-16, -11, 57, 52, 0xff6a3a);
// a trader's line of bronze ingots moving along the causeway (ch 10, "goods ... such as metal")
const ingots = new THREE.InstancedMesh(new THREE.BoxGeometry(0.5, 0.25, 0.3), A.mat.bronze, 10); ingots.count = 0; ingots.frustumCulled = false; V.G.add(ingots);

// ------------------------------------------------------------------ camera keys
// K(t, position, look-at, {fov, cut, sh:[size]}). Keys between cuts form one smooth spline (never stops).
const KEYS = [];
const K = (t, p, l, o = {}) => KEYS.push({ t, p, l, fov: o.fov, cut: !!o.cut, sh: o.sh });
const add3 = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const TR = [19, W.DIG_GROUND, 21], PATCH = [(V.patch[0] + V.patch[2]) / 2, W.TRENCH_FLOOR + 0.1, (V.patch[1] + V.patch[3]) / 2];
const CZ = W.CAUSE_Z, CX = W.xr(W.CAUSE_Z), CW = [CX, 0.6, CZ];
const sk = (x = 0) => [SX.skull + x, SY + 0.98, 0];
const wt = (x, z = 0) => [SX.weapons + x, SY + 0.86, z];
const kt = (x, z = 0) => [SX.kit + x, SY + 0.84, z];

// ---- 00 COLD OPEN
K(0, [-60, 70, -170], [0, 0, -30], { fov: 42, sh: 120 });
K(S(0, 1) - 0.6, [10, 9, -58], [FIND[0], 0, FIND[2]], { sh: 30 });
K(S(0, 2), add3(FIND, [1.6, 1.6, -1.9]), FIND, { sh: 6 });
K(S(0, 3), add3(FIND, [0.32, 0.42, -0.3]), add3(FIND, [0.02, 0.04, 0.0]), { fov: 34, sh: 1.5 });
K(S(0, 4), add3(FIND, [0.0, 0.36, -0.36]), add3(FIND, [0.02, 0.04, 0.0]));
K(S(0, 6), add3(FIND, [-0.45, 0.7, -0.6]), add3(FIND, [0, 0.03, 0]));
K(E(0, 6) + 0.25, add3(FIND, [-1.8, 1.6, -2.6]), FIND, { sh: 6 });
K(S(0, 7) + 0.2, [42, 26, 2], [TR[0], 0, TR[2]], { cut: true, fov: 40, sh: 40 });
K(S(0, 9), [6, 15, -8], [30, 0, 22]);
K(S(0, 11) - 0.2, [14, 8, 2], [32, 1, 24]);
K(S(0, 11), add3(sk(), [0.62, 0.22, 0.75]), sk(), { cut: true, fov: 32, sh: 4 });
K(S(0, 12) - 0.1, add3(sk(), [-0.25, 0.14, 0.62]), sk());
K(S(0, 12), [-120, 45, 20], [CX, 0, CZ], { cut: true, fov: 40, sh: 140 });
K(S(0, 13), [-60, 28, 50], [CX, 0, CZ]);
K(S(0, 13) + 3.3, [-30, 120, 60], [CX - 5, 0, CZ + 10]);
K(S(0, 14) - 0.3, add3(mp(13.3, 51.5), [-6, 34, 26]), mp(14.5, 50.5), { cut: true, fov: 40, sh: 70 });
K(E(0, 14) + 0.1, add3(mp(13.3, 51.5), [-2, 24, 16]), mp(13.5, 51.5));
K(S(0, 15), [52, 11, 46], CW, { cut: true, sh: 60 });
K(CE(0) + 1.0, [36, 6, 58], CW);
// ---- 01 THE BONE IN THE RIVERBANK
K(GAPS[1] + 1.2, [-70, 40, 175], [0, 0, 70], { cut: true, fov: 42, sh: 140 });
K(S(1, 1), [-40, 26, 110], [W.xr(60), 0, 60]);
K(S(1, 2), [W.xr(-20) - 6, 3.2, -6], [W.xr(-40) - 28, 0.8, -42], { sh: 50 });
K(S(1, 3), [W.xr(-5) + 6, 6, -28], [W.xr(10), 0, 8]);
K(S(1, 4), add3(FIND, [4, 2.6, -4.5]), FIND, { cut: true, sh: 12 });
K(S(1, 5), add3(FIND, [6, 4, 2]), add3(FIND, [4, 0, 10]));
K(S(1, 5) + 1.0, [36, 14, 8], TR, { cut: true, sh: 30 });
K(S(1, 6), [27, 5.5, 16], PATCH);
K(S(1, 7), add3(wt(-0.55, 0.15), [0.2, 0.42, 0.75]), wt(-0.55, 0.15), { cut: true, fov: 34, sh: 4 });
K(S(1, 8), add3(wt(-0.5, 0.55), [0.5, 0.4, 0.8]), wt(-0.6, 0.45));
K(S(1, 9), add3(wt(-0.6, 0.35), [-0.6, 0.65, 1.0]), wt(-0.6, 0.35));
K(S(1, 11), [48, 30, -6], TR, { cut: true, fov: 40, sh: 40 });
K(S(1, 12), [40, 22, 40], TR);
K(S(1, 13), [W.xr(18) - 8, 2.5, 8], [W.xr(22), -0.5, 22], { sh: 25 });
K(S(1, 14), [TR[0] - 6, 3.5, 12], [TR[0] + 1, 0, 19]);
K(S(1, 15), [TR[0] + 9, 9, 10], PATCH);
K(CE(1) + 0.6, [TR[0] + 8, 11, 16], PATCH);
// ---- 02 SOMETHING IS WRONG
K(GAPS[2] + 1.2, [TR[0] - 12, 14, 5], PATCH, { cut: true, sh: 30 });
K(S(2, 1), [TR[0] - 5, 10, 8], PATCH);
K(S(2, 2), [SX.grave - 1.6 - 1.8, SY + 2.3, 2.6], [SX.grave - 1.6, SY + 0.5, 0], { cut: true, fov: 36, sh: 6 });
K(S(2, 4), [SX.grave - 1.6 + 0.3, SY + 1.8, 1.8], [SX.grave - 1.6, SY + 0.5, 0]);
K(S(2, 5), [SX.grave - 1.6 + 0.9, SY + 1.4, 1.3], [SX.grave - 1.9, SY + 0.5, 0.1]);
K(S(2, 6), [SX.grave + 0.2, SY + 1.9, 2.2], [SX.grave + 0.6, SY + 0.5, 0]);
K(S(2, 7), [SX.grave + 1.9, SY + 1.5, 1.6], [SX.grave + 1.6, SY + 0.5, 0]);
K(S(2, 8), add3(PATCH, [-3.2, 4.4, -4.2]), PATCH, { cut: true, fov: 40, sh: 12 });
K(S(2, 9), add3(PATCH, [2.5, 3.6, -3.8]), PATCH);
K(S(2, 10), [56, 9, 2], [36, 1.5, 22], { sh: 40 });
K(S(2, 13), [44, 7, 34], [34, 1.5, 22]);
K(S(2, 13), add3(sk(), [0.15, 0.4, 1.05]), sk(), { cut: true, fov: 34, sh: 4 });
K(S(2, 15), add3(sk(), [-0.35, 0.32, 0.8]), sk());
K(S(2, 16), add3(sk(-0.7), [-0.15, 0.3, 0.42]), sk(-0.7));
K(S(2, 17), add3(sk(), [0.28, 0.2, 0.26]), add3(sk(), [0.05, 0.06, 0.0]), { fov: 30 });
K(S(2, 19), add3(sk(), [0.35, 0.3, 0.4]), sk());
K(S(2, 20), add3(sk(0.7), [0.1, 0.32, 0.42]), sk(0.7));
K(S(2, 21), [SX.grid + 6, SY + 7, 8], [SX.grid, SY + 0.2, 0], { cut: true, fov: 36, sh: 8 });
K(S(2, 22), [SX.grid + 2, SY + 4.5, 7], [SX.grid, SY + 0.3, 0]);
K(CE(2) + 0.6, [SX.grid - 1, SY + 3.5, 6], [SX.grid, SY + 0.3, 0]);
// ---- 03 A WORLD WITHOUT WRITING
K(GAPS[3] + 1.2, add3(mp(18, 46), [0, 60, 40]), mp(18, 44), { cut: true, fov: 40, sh: 70 });
K(S(3, 1), add3(mp(26, 36), [0, 40, 30]), mp(26, 37));
K(S(3, 2), add3(mp(31, 30), [-4, 18, 14]), mp(31, 30.5));
K(S(3, 3), add3(mp(34, 39.5), [-5, 17, 13]), mp(34, 39.7));
K(S(3, 4), add3(mp(22.8, 37.8), [-4, 14, 12]), mp(22.8, 38.2));
K(S(3, 5), add3(mp(12, 50), [0, 26, 24]), mp(12, 53));
K(S(3, 8), add3(mp(10, 54), [0, 20, 16]), mp(12, 55));
K(S(3, 9), [-150, 60, -40], [0, 0, 40], { cut: true, fov: 42, sh: 140 });
K(S(3, 10), [-140, W.h(-140, -8) + 9, -8], [-110, W.h(-110, 20) + 2, 20]);
K(S(3, 10) + 4.5, [-128, W.h(-128, -14) + 13, -14], [-106, W.h(-106, 14), 14]);
K(S(3, 11), [-70, 40, 90], [-20, 0, 60]);
K(S(3, 12), [CX - 50, 9, CZ - 25], [CX - 30, 1, CZ], { sh: 50 });
K(S(3, 13), [CX + 30, 30, CZ - 50], [CX, 0, CZ]);
K(CE(3) + 0.6, [CX + 40, 38, CZ - 60], [CX, 0, CZ]);
// ---- 04 THE CROSSING
K(GAPS[4] + 1.2, [CX - 90, 45, CZ - 70], [CX, 0, CZ], { cut: true, fov: 40, sh: 140 });
K(S(4, 1), [CX - 60, 34, CZ - 50], [CX, 0, CZ]);
K(S(4, 2), [CX - 75, 12, CZ - 18], [CX + 10, 0, CZ]);
K(S(4, 3), [CX - 30, 18, CZ - 30], [CX, 0, CZ]);
K(S(4, 5), [CX - 40, 5, CZ - 6], [CX + 20, 0.5, CZ], { sh: 50 });
K(S(4, 7), [CX + 14, 16, CZ - 26], [CX, 0, CZ + 8]);
K(S(4, 9), [CX - 40, 2.2, CZ + 1.2], [CX + 10, 1.0, CZ], { sh: 40 });
K(S(4, 11), [CX - 14, 2.6, CZ + 4], [CX + 4, 0.5, CZ - 2]);
K(S(4, 12), [CX - 32, 8, CZ + 16], [CX - 18, 1, CZ]);
K(S(4, 13), [CX + 32, 7, CZ - 14], [CX + 12, 1, CZ]);
K(S(4, 14), [CX, 55, CZ - 30], [CX, 0, CZ], { sh: 80 });
K(CE(4) + 0.6, [CX + 6, 60, CZ - 20], [CX, 0, CZ]);
// ---- 05 THE WEAPONS
K(GAPS[5] + 1.2, [CX - 24, 6, CZ + 18], [CX - 4, 1.2, CZ], { cut: true, fov: 40, sh: 40 });
K(S(5, 2), add3(wt(-0.2, -0.5), [-0.6, 0.6, 1.4]), wt(-0.2, -0.3), { cut: true, fov: 36, sh: 6 });
K(S(5, 3), add3(wt(-1.85, 0.2), [0.3, 0.5, 0.9]), wt(-1.75, 0.2));
K(S(5, 4), add3(wt(-0.6, 0.35), [0.2, 0.55, 0.9]), wt(-0.6, 0.35));
K(S(5, 5), add3(wt(0.45, 0.05), [-0.2, 0.42, 0.6]), wt(0.45, 0.05), { fov: 32 });
K(S(5, 7), add3(wt(0.8, 0.1), [0.2, 0.6, 1.0]), wt(0.9, 0.1));
K(S(5, 8), add3(wt(1.25, 0.15), [0.1, 0.3, 0.42]), wt(1.25, 0.15));
K(S(5, 9), add3(wt(2.05, 0.0), [0.1, 0.45, 0.8]), add3(wt(2.05, 0), [0, 0.15, 0]));
K(S(5, 11), [CX - 40, 5, CZ + 14], [CX - 20, 1.8, CZ], { cut: true, fov: 40, sh: 40 });
K(S(5, 12), [CX - 26, 3.5, CZ + 8], [CX - 16, 2.0, CZ]);
K(S(5, 13), add3(FIND, [0.3, 0.4, -0.3]), add3(FIND, [0.02, 0.04, 0]), { cut: true, fov: 34, sh: 1.5 });
K(S(5, 14), [CX - 12, 1.8, CZ + 8], [CX - 20, 2.4, CZ], { cut: true, fov: 40, sh: 30 });
K(S(5, 15), [CX - 6, 3, CZ + 12], [CX - 20, 2.0, CZ]);
K(CE(5) + 0.6, [CX - 2, 6, CZ + 18], [CX - 18, 1.5, CZ]);
// ---- 06 THE DEAD
K(GAPS[6] + 1.2, [TR[0] + 30, 22, 0], [TR[0] + 5, 0, 22], { cut: true, fov: 40, sh: 60 });
K(S(6, 1), [TR[0] + 20, 40, -20], [TR[0], 0, 22]);
K(S(6, 3), [TR[0] + 20, 85, -60], [TR[0], 0, 22], { sh: 120 });
K(S(6, 4), [TR[0] + 10, 55, -30], [TR[0], 0, 22]);
K(S(6, 5), [CX + 30, 8, CZ + 20], [CX, 0.5, CZ], { cut: true, sh: 40 });
K(S(6, 7), [CX + 18, 4, CZ + 12], [CX + 4, 0.5, CZ]);
K(S(6, 8), [SX.grave + 1.6 + 0.9, SY + 1.8, 2.0], [SX.grave + 1.6, SY + 0.5, 0], { cut: true, fov: 36, sh: 6 });
K(S(6, 9), [SX.block - 6, SY + 6, 9], [SX.block, SY + 1.2, 0], { cut: true, fov: 38, sh: 12 });
K(S(6, 10), [SX.block + 4, SY + 4, 8], [SX.block + 1, SY + 1.2, 0]);
K(S(6, 11), [SX.block + 7, SY + 3, 5], [SX.block + 1, SY + 1.2, 0]);
K(S(6, 12), [CX - 30, 4, CZ + 12], [CX - 10, 1.6, CZ], { cut: true, fov: 40, sh: 40 });
K(CE(6) + 0.6, [CX - 22, 3, CZ + 10], [CX - 8, 1.6, CZ]);
// ---- 07 HOW MANY FOUGHT?
K(GAPS[7] + 1.2, [SX.count + 6, SY + 5, 8], [SX.count, SY, 0], { cut: true, fov: 38, sh: 20 });
K(S(7, 1), [SX.count + 12, SY + 14, 20], [SX.count, SY, 0], { sh: 30 });
K(S(7, 3), [SX.count + 18, SY + 34, 42], [SX.count, SY, 0], { sh: 45 });
K(S(7, 4), [-160, 70, -60], [0, 0, 60], { cut: true, fov: 42, sh: 140 });
K(S(7, 5), [CX - 70, 14, CZ - 30], [CX - 30, 1, CZ], { sh: 60 });
K(S(7, 9), [CX - 30, 6, CZ - 14], [CX - 10, 1.5, CZ]);
K(CE(7) + 0.6, [CX - 20, 4, CZ - 9], [CX - 6, 1.5, CZ]);
// ---- 08 THE TOOLKIT IN THE RIVER
K(GAPS[8] + 1.2, [W.xr(30) - 8, 4, 14], [W.xr(24), -0.6, 24], { cut: true, fov: 40, sh: 25 });
K(S(8, 1), add3(kt(-0.2, -0.1), [0.3, 0.9, 1.4]), kt(0.0, -0.1), { cut: true, fov: 34, sh: 4 });
K(S(8, 2), add3(kt(0.0, -0.3), [0.05, 0.28, 0.38]), kt(0.02, -0.3), { fov: 30 });
K(S(8, 3), add3(kt(0.22, -0.3), [0.05, 0.25, 0.36]), kt(0.24, -0.3));
K(S(8, 4), add3(kt(0.48, -0.3), [0.05, 0.25, 0.36]), kt(0.5, -0.3));
K(S(8, 5), add3(kt(0.06, -0.02), [0.0, 0.25, 0.36]), kt(0.06, -0.02));
K(S(8, 6), add3(kt(0.45, 0.06), [0.0, 0.32, 0.45]), kt(0.45, 0.06));
K(S(8, 7), add3(kt(0.2, -0.1), [0.4, 0.75, 1.1]), kt(0.2, -0.1), { fov: 34 });
K(S(8, 7) + 4.5, add3(kt(0.3, -0.05), [0.2, 0.55, 0.8]), kt(0.32, -0.05));
K(S(8, 8) + 2.5, add3(kt(0.45, 0.06), [-0.1, 0.36, 0.5]), kt(0.45, 0.06), { fov: 32 });
K(S(8, 9), add3(mp(14, 50.5), [-3, 30, 20]), mp(14, 50.5), { cut: true, fov: 40, sh: 70 });
K(S(8, 10), add3(kt(0.3, 0.05), [-0.4, 0.6, 0.9]), kt(0.4, 0.05), { cut: true, fov: 34, sh: 4 });
K(S(8, 11) + 2.5, add3(kt(0.42, 0.05), [-0.15, 0.4, 0.55]), kt(0.45, 0.05), { fov: 32 });
K(S(8, 12), add3(mp(14, 51), [0, 34, 22]), mp(14, 49), { cut: true, fov: 40, sh: 70 });
K(CE(8) + 0.6, add3(mp(14, 50), [0, 28, 16]), mp(14, 48.5));
// ---- 09 WARRIORS FROM THE SOUTH
K(GAPS[9] + 1.2, [SX.arrows - 2, SY + 3.4, 3.6], [SX.arrows - 2, SY, -0.9], { cut: true, fov: 38, sh: 10 });
K(S(9, 1) + 0.5, [SX.arrows - 1.6, SY + 2.9, 2.7], [SX.arrows - 1.8, SY, -0.9]);
K(S(9, 1) + 4.2, [SX.arrows + 1.5, SY + 6, 6.5], [SX.arrows + 2, SY, 0.5]);
K(S(9, 2), [SX.arrows - 2.0, SY + 2.0, 2.4], [SX.arrows - 2.0, SY, 0]);
K(S(9, 4), add3(mp(13, 51), [-4, 26, 22]), mp(13.5, 50.5), { cut: true, fov: 40, sh: 70 });
K(S(9, 5), add3(mp(13.5, 51.5), [3, 22, 18]), mp(13.5, 51));
K(S(9, 7), [CX - 45, 7, CZ + 16], [CX - 18, 1.5, CZ], { cut: true, sh: 40 });
K(S(9, 8), add3(mp(13, 51), [-3, 24, 20]), mp(13.5, 50.8), { cut: true, sh: 70 });
K(S(9, 9) + 1.5, add3(mp(13.4, 50.7), [-1.5, 19, 15]), mp(13.5, 50.7));
K(S(9, 10), add3([SX.dna - 1.2, SY + 1.05, 0], [0.5, 0.25, 0.7]), [SX.dna - 1.2, SY + 1.05, 0], { cut: true, fov: 32, sh: 4 });
K(S(9, 11), add3([SX.dna - 1.2, SY + 1.05, 0], [-0.5, 0.3, 0.8]), [SX.dna - 1.2, SY + 1.05, 0]);
K(S(9, 12), [SX.dna, SY + 1.6, 4.2], [SX.dna, SY + 0.6, 0.6], { fov: 38 });
K(S(9, 14), [SX.dna + 2.6, SY + 1.8, 3.0], [SX.dna + 1.4, SY + 1.3, -0.4]);
K(S(9, 15), [SX.dna - 0.4, SY + 0.9, 2.6], [SX.dna - 0.3, SY + 0.1, 1.0]);
K(S(9, 16), add3(mp(16, 47), [0, 40, 30]), mp(16, 47), { cut: true, fov: 40, sh: 70 });
K(CE(9) + 0.6, add3(mp(14, 50), [0, 32, 22]), mp(14, 50));
// ---- 10 WHY HERE?
K(GAPS[10] + 1.2, add3(mp(14, 51), [6, 30, 22]), mp(14, 51), { cut: true, fov: 40, sh: 70 });
K(S(10, 3), [CX - 60, 18, CZ - 20], [CX, 0, CZ], { cut: true, sh: 60 });
K(S(10, 5), [CX - 30, 6, CZ - 9], [CX - 10, 0.6, CZ]);
K(S(10, 6), [CX + 40, 10, CZ + 30], [CX, 0.6, CZ]);
K(S(10, 7), add3(mp(24, 40), [0, 50, 34]), mp(24, 39), { cut: true, sh: 70 });
K(S(10, 9), add3(mp(26, 38), [4, 38, 26]), mp(26, 37));
K(S(10, 10), [CX + 30, 5, CZ - 14], [CX, 0, CZ], { cut: true, sh: 40 });
K(CE(10) + 0.6, [CX + 20, 3.5, CZ - 10], [CX - 2, 0, CZ]);
// ---- 11 WHAT IT CHANGES
K(GAPS[11] + 1.2, [-138, W.h(-138, 0) + 9, 0], [-110, W.h(-110, 20) + 2, 20], { cut: true, fov: 42, sh: 60 });
K(S(11, 0) + 6, [-124, W.h(-124, -12) + 15, -12], [-106, W.h(-106, 18), 18]);
K(S(11, 1), [CX - 80, 40, CZ - 40], [CX, 0, CZ], { sh: 140 });
K(S(11, 2), [CX - 50, 14, CZ - 20], [CX - 10, 1, CZ], { sh: 60 });
K(S(11, 5), [CX - 18, 3.0, CZ + 9], [CX - 26, 2.0, CZ], { sh: 30 });
K(S(11, 6), [CX + 16, 2.6, CZ - 8], [CX + 6, 1.6, CZ]);
K(S(11, 7), [CX + 30, 16, CZ + 26], [CX, 0.5, CZ], { sh: 50 });
K(S(11, 8), [CX - 10, 90, CZ - 60], [CX, 0, CZ], { sh: 140 });
K(S(11, 11), [CX - 30, 60, CZ - 40], [CX, 0, CZ]);
K(S(11, 13), [SX.block - 7, SY + 4, 8], [SX.block, SY + 1.2, 0], { cut: true, fov: 38, sh: 12 });
K(CE(11) + 0.6, [SX.block - 2, SY + 3, 9], [SX.block + 1, SY + 1.0, 0]);
// ---- 12 STILL UNDER THE PEAT
K(GAPS[12] + 1.2, [TR[0] + 60, 50, -40], [TR[0] + 10, 0, 22], { cut: true, fov: 40, sh: 120 });
K(S(12, 1), [SX.block + 6, SY + 3.0, 7], [SX.block, SY + 1.0, 0], { cut: true, fov: 38, sh: 12 });
K(S(12, 2), [SX.block - 4, SY + 2.4, 6], [SX.block - 1, SY + 0.9, 0]);
K(S(12, 3), [CX - 40, 5, CZ + 20], [CX - 10, 1.5, CZ], { cut: true, fov: 40, sh: 40 });
K(S(12, 5), [CX - 20, 30, CZ - 30], [CX, 0, CZ], { sh: 80 });
K(S(12, 6), add3(FIND, [1.4, 0.9, -1.8]), FIND, { cut: true, sh: 6 });
K(E(12, 6) - 1.0, add3(FIND, [0.5, 0.6, -0.6]), FIND, { fov: 36, sh: 1.5 });
K(TOTAL, add3(FIND, [0.3, 0.42, -0.34]), add3(FIND, [0.02, 0.03, 0]));

// build spline segments
KEYS.sort((a, b) => a.t - b.t);
const SEGS = []; for (const k of KEYS) { if (!SEGS.length || k.cut) SEGS.push([]); SEGS[SEGS.length - 1].push(k); }
{ let fov = 40, sh = 40; for (const k of KEYS) { if (k.fov === undefined) k.fov = fov; else fov = k.fov; if (k.sh === undefined) k.sh = sh; else sh = k.sh; } }
const CUTS = SEGS.slice(1).map((s) => s[0].t);
const v3 = (a) => new THREE.Vector3(...a);
function spline(seg, t, key) {
  const n = seg.length, P_ = (i) => v3(seg[i][key]);
  if (n === 1) return P_(0);
  const tan = (i) => { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1); return P_(b).sub(P_(a)).divideScalar(seg[b].t - seg[a].t); };
  if (t <= seg[0].t) return P_(0).add(tan(0).multiplyScalar(t - seg[0].t));
  if (t >= seg[n - 1].t) { if (key === 'l') return P_(n - 1); const x = t - seg[n - 1].t; return P_(n - 1).add(tan(n - 1).multiplyScalar(0.8 * (1 - Math.exp(-x / 0.8)))); } // drift on, slowing; the look-at point holds
  let i = 0; while (i < n - 2 && t > seg[i + 1].t) i++;
  const dt = seg[i + 1].t - seg[i].t, u = (t - seg[i].t) / dt, u2 = u * u, u3 = u2 * u;
  return P_(i).multiplyScalar(2 * u3 - 3 * u2 + 1).add(tan(i).multiplyScalar(dt * (u3 - 2 * u2 + u))).add(P_(i + 1).multiplyScalar(-2 * u3 + 3 * u2)).add(tan(i + 1).multiplyScalar(dt * (u3 - u2)));
}
function camAt(t) {
  let s = SEGS[0]; for (const g of SEGS) if (g[0].t <= t) s = g;
  let i = 0; while (i < s.length - 1 && s[i + 1].t <= t) i++;
  const a = s[i], b = s[Math.min(i + 1, s.length - 1)], u = b === a ? 0 : ease.inOutSine(clamp01((t - a.t) / (b.t - a.t)));
  return { p: spline(s, t, 'p'), l: spline(s, t, 'l'), fov: lerp(a.fov, b.fov, u), sh: lerp(a.sh, b.sh, u), cutT: s[0].t };
}

// ------------------------------------------------------------------ overlays
const OV = document.getElementById('ov'), LBL = [];
// L(type, t0, t1, html, at?) types: pin (3D point), lt (lower third), big, stamp, note
const L = (type, t0, t1, html, at = null, cls = '') => { const el = document.createElement('div'); el.className = `l ${type} ${cls}`; el.innerHTML = html; OV.appendChild(el); LBL.push({ type, t0, t1, el, at }); };
const pin = (t0, t1, b, i, at, cls) => L('pin', t0, t1, `<b>${b}</b>${i ? `<i>${i}</i>` : ''}`, at, cls);
const lt = (t0, t1, k, b, s) => L('lt', t0, t1, `<i>${k}</i><b>${b}</b>${s ? `<s>${s}</s>` : ''}`);
const big = (t0, t1, b, i, cls = '') => L('big', t0, t1, `<b>${b}</b>${i ? `<i>${i}</i>` : ''}`, null, cls);
const stamp = (t0, t1, k, b) => L('stamp', t0, t1, `<i>${k}</i><b>${b}</b>`);
const note = (t0, t1, txt) => L('note', t0, t1, txt);
const COUNT = []; const counter = (t0, t1, from, to, sub, fmt = (n) => Math.round(n).toLocaleString('en-US'), cls = '') => { L('big', t0, t1, `<b></b><i>${sub}</i>`, null, cls); COUNT.push({ l: LBL[LBL.length - 1], from, to, fmt }); };

// 00
stamp(S(0, 0) + 0.4, S(0, 2) - 0.3, 'NORTHERN GERMANY', 'SUMMER 1996');
pin(S(0, 2) + 0.3, S(0, 3) + 2.6, 'HUMAN ARM BONE', 'the humerus', add3(FIND, [-0.06, 0.06, 0]));
pin(S(0, 3) + 0.8, S(0, 4) - 0.1, 'FLINT ARROWHEAD', 'still lodged in the bone', add3(FIND, [0.04, 0.035, 0.0]));
big(S(0, 4), S(0, 6) - 0.1, 'ONE BONE', 'one arrowhead', 'mid');
counter(S(0, 8) + 1.2, S(0, 9) - 0.2, 0, 12000, 'human bones', (n) => `${Math.round(n).toLocaleString('en-US')}+`);
counter(S(0, 9) + 0.1, S(0, 11) - 0.2, 0, 150, 'people, most of them young men', (n) => `≈ ${Math.round(n)}`);
stamp(S(0, 12) + 0.6, S(0, 13) - 0.2, 'TOLLENSE VALLEY', 'c. 1250 BC');
pin(S(0, 14) + 0.9, E(0, 14) + 0.6, '&gt; 500 km', 'from the south', mp(12.0, 51.2, 2.6), 'nostem');
note(S(0, 15), CE(0), 'Reconstruction');
// 01
pin(S(1, 1) - 0.2, S(1, 2) - 0.3, 'TOLLENSE', 'river', [W.xr(70), 1.5, 70], 'nostem');
lt(S(1, 1) + 0.5, S(1, 3) - 0.3, 'Mecklenburg-Western Pomerania', 'Near Weltzin', 'about 140 km north of Berlin');
pin(S(1, 7) + 0.3, S(1, 8) - 0.2, 'WOODEN CLUB', 'carved from ash', wt(-0.55, 0.15));
pin(S(1, 8) + 0.4, S(1, 10) + 1.2, 'HAMMER-SHAPED CLUB', 'blackthorn (sloe) wood', wt(-0.2, 0.55));
lt(S(1, 12) + 0.3, S(1, 13) - 0.2, 'From 2007', 'Systematic excavation', 'State heritage office of Mecklenburg-Western Pomerania · University of Greifswald');
pin(S(1, 13) + 0.3, S(1, 14) - 0.1, 'DIVERS', 'searching the riverbed', [W.xr(22), 0.8, 22]);
// 02
pin(S(2, 4) + 0.2, S(2, 5) - 0.1, 'LAID OUT', 'a typical burial', [SX.grave - 1.6, SY + 0.75, 0]);
pin(S(2, 5) + 0.3, S(2, 6) - 0.1, 'GRAVE GOODS', 'pottery · jewellery · tools', [SX.grave - 2.5, SY + 0.75, 0.42]);
pin(S(2, 7) + 0.2, S(2, 8) - 0.2, 'TOLLENSE', 'jumbled, skulls apart from bodies', [SX.grave + 1.6, SY + 0.9, 0]);
counter(S(2, 8) + 1.0, S(2, 9) - 0.1, 0, 1478, 'bones in just 12 square metres');
lt(S(2, 11) - 0.3, S(2, 13) - 0.3, 'The dead', 'Mostly men aged about 20–40', 'no old people · few if any children');
pin(S(2, 14) + 0.2, S(2, 15) + 1.2, 'MORE THAN 40 SKULLS', 'found so far', add3(sk(), [0, 0.32, 0]));
pin(S(2, 16) + 0.2, S(2, 17) - 0.1, 'HEAVY BLOW', 'skull fractured', add3(sk(-0.7), [0, 0.17, 0]));
pin(S(2, 17) + 0.4, S(2, 19) - 0.1, 'BRONZE ARROWHEAD', 'still stuck in the bone', add3(sk(), [0.06, 0.13, 0]));
big(S(2, 18), S(2, 19) - 0.1, 'NOT HEALED', '', 'mid');
pin(S(2, 20) + 0.3, S(2, 21) - 0.1, 'HEALED INJURY', 'from earlier in life', add3(sk(0.7), [-0.04, 0.15, 0.04]));
big(S(2, 21) + 0.3, S(2, 22) - 0.1, '≈ 1 IN 4', 'skeletons with old, healed injuries', 'mid');
// 03
stamp(S(3, 0) + 0.3, S(3, 1) - 0.2, 'EUROPE', 'c. 1250 BC');
pin(S(3, 2) + 0.2, S(3, 3) - 0.1, 'EGYPT', 'Ramesses II', mp(31.0, 30.2, 1.0));
pin(S(3, 3) + 0.2, S(3, 4) - 0.1, 'HITTITES', 'Anatolia', mp(34.0, 39.8, 1.0));
pin(S(3, 4) + 0.2, S(3, 5) - 0.1, 'MYCENAE', 'records on clay tablets', mp(22.76, 37.9, 1.0));
pin(S(3, 5) + 0.4, S(3, 9) - 0.2, 'NO WRITING', 'no kings’ lists · no chronicles', mp(12.0, 54.5, 1.0), 'nostem');
lt(S(3, 10) + 0.3, S(3, 11) + 3.0, 'Northern Europe', 'No towns', 'small farms and hamlets · a few people per km²');
pin(S(3, 12) + 0.5, S(3, 13) - 0.2, 'THE OLD VIEW', 'a raid, a feud, a few dozen men', [CX - 30, 4, CZ]);
note(S(3, 9), CE(3), 'Reconstruction · c. 1250 BC');
// 04
stamp(S(4, 0) + 0.3, S(4, 1) - 0.2, '2013', 'GEOPHYSICAL SURVEY');
pin(S(4, 2) + 0.3, S(4, 3) - 0.1, 'CAUSEWAY', 'about 120 m · wooden posts and stone', [CX - 30, 3, CZ]);
pin(S(4, 7) + 0.3, S(4, 8) + 2.0, 'FINDS ALONG THE RIVER', 'schematic', [W.xr(85) + 6, 4, 85]);
pin(S(4, 12) + 0.2, S(4, 13) - 0.1, 'TRYING TO CROSS', '', [CX - 18, 4.2, CZ]);
pin(S(4, 13) + 0.2, S(4, 14) - 0.1, 'TRYING TO STOP THEM', '', [CX + 12, 4.2, CZ]);
note(S(4, 8), CE(4), 'Reconstruction · numbers and positions schematic');
// 05
pin(S(5, 2), S(5, 3) - 0.1, 'SPEARS', '', wt(0.0, -0.5));
pin(S(5, 3), S(5, 4) - 0.1, 'KNIVES', '', wt(-1.75, 0.2));
pin(S(5, 4), S(5, 5) - 0.1, 'WOODEN CLUBS', '', wt(-0.6, 0.35));
pin(S(5, 6), S(5, 6) + 2.6, 'BRONZE', 'arrowheads', wt(0.47, -0.1));
pin(S(5, 6) + 2.6, S(5, 7) - 0.1, 'FLINT', 'the older technology', wt(0.46, 0.2));
lt(S(5, 7) + 0.2, S(5, 8) - 0.1, 'River section', 'No complete sword found', '');
pin(S(5, 8) + 0.3, S(5, 9) - 0.1, 'CUT MARK', 'looks like a sword wound', add3(wt(1.25, 0.15), [0.05, 0.02, 0]));
counter(S(5, 10) + 0.2, S(5, 11) - 0.1, 0, 5, 'horses, at least', (n) => `${Math.round(n)}`);
lt(S(5, 14) + 0.5, S(5, 16) + 2.0, 'One interpretation', 'An archer on foot, a rider above', 'not a certainty');
note(S(5, 11), S(5, 13), 'Reconstruction');
// 06
counter(S(6, 0) + 0.3, S(6, 0) + 2.8, 0, 150, 'people', (n) => `≈ ${Math.round(n)}`);
counter(S(6, 0) + 2.8, S(6, 0) + 5.4, 0, 12500, 'bones', (n) => `≈ ${Math.round(n).toLocaleString('en-US')}`);
counter(S(6, 0) + 5.4, S(6, 1) - 0.1, 0, 300, 'metal finds', (n) => `≈ ${Math.round(n)}`);
pin(S(6, 2) + 0.3, S(6, 4) - 0.1, '≈ 460 m² EXCAVATED', 'by 2017', [21.5, 3.5, 11]);
pin(S(6, 3) + 0.3, S(6, 5) - 0.1, 'AT LEAST 10× LARGER', 'the estimated battlefield', [20, 4, -11]);
pin(S(6, 7) + 0.2, S(6, 8) - 0.1, 'STRIPPED', 'weapons · ornaments · metal', [CX + 4, 2.4, CZ]);
pin(S(6, 9) + 1.0, S(6, 10) - 0.1, 'PEAT', 'covering the bones slowly', [SX.block - 2, SY + 2.0, 2]);
lt(S(6, 10) + 0.3, S(6, 12) - 0.2, 'Mass sacrifice?', 'Considered — and judged unlikely', '');
note(S(6, 5), S(6, 8), 'Reconstruction');
// 07
counter(S(7, 0) + 0.2, S(7, 1) - 0.1, 0, 150, 'found', (n) => `${Math.round(n)}`);
big(S(7, 1) + 0.3, S(7, 2) - 0.1, '750 – 1,000+', 'estimated dead');
big(S(7, 3) + 0.2, S(7, 4) - 0.1, '2,000 – 5,000+', 'estimated fighters');
big(S(7, 5), S(7, 6) - 0.05, 'GATHER', '', 'mid'); big(S(7, 6), S(7, 7) - 0.05, 'FEED', '', 'mid'); big(S(7, 7), S(7, 8) - 0.05, 'MOVE', '', 'mid'); big(S(7, 8), S(7, 9) - 0.1, 'LEAD', '', 'mid');
big(S(7, 10), CE(7) + 1.2, 'AN ARMY', '');
note(S(7, 4), CE(7), 'Reconstruction');
// 08
stamp(S(8, 0) + 0.3, S(8, 1) - 0.2, '2016', 'DIVERS IN THE RIVERBED');
counter(S(8, 1) + 1.0, S(8, 2) - 0.1, 0, 31, 'bronze objects', (n) => `${Math.round(n)}`);
pin(S(8, 2), S(8, 3) - 0.1, 'CHISEL', '', kt(0.0, -0.3));
pin(S(8, 3), S(8, 4) - 0.1, 'AWL', 'birch-wood handle', kt(0.22, -0.3));
pin(S(8, 4), S(8, 5) - 0.1, 'KNIFE', '', kt(0.52, -0.3));
pin(S(8, 5), S(8, 6) - 0.1, '3 CYLINDERS', '', kt(0.06, -0.02));
pin(S(8, 6), S(8, 7) - 0.1, 'SCRAP BRONZE', 'cut into small pieces', kt(0.45, 0.06));
lt(S(8, 7) + 0.3, S(8, 8) + 2.5, 'Published 2019', 'A warrior’s personal kit?', 'lost in the river during the fighting');
pin(S(8, 9) + 0.4, S(8, 10) - 0.1, 'SOUTHERN CENTRAL EUROPE?', 'a possible origin', mp(14.5, 48.6, 1.0), 'nostem');
lt(S(8, 10) + 0.2, S(8, 12) - 0.2, 'Not everyone agrees', 'Why carry scrap metal into battle?', '');
// 09
stamp(S(9, 0) + 0.3, S(9, 1) - 0.2, '2024 STUDY', 'THE ARROWHEADS');
pin(S(9, 1) + 0.5, S(9, 3), '54', 'bronze arrowheads from Tollense', [SX.arrows - 2.0, SY + 0.3, -0.9], 'nostem');
pin(S(9, 1) + 3.0, S(9, 2) - 0.1, '4,700+', 'compared from across Central Europe', [SX.arrows + 3.9, SY + 0.3, -2.1], 'nostem');
pin(S(9, 4) + 0.5, S(9, 5) - 0.1, 'BAVARIA', 'today', mp(11.6, 48.6, 0.6));
pin(S(9, 4) + 0.9, S(9, 5) - 0.1, 'MORAVIA', 'today', mp(16.9, 49.3, 0.6));
pin(S(9, 4) + 2.0, S(9, 7) - 0.1, '&gt; 500 km', '', mp(14.0, 51.4, 2.6), 'nostem');
pin(S(9, 4) + 0.3, S(9, 7) - 0.1, 'TOLLENSE', '', mp(13.28, 53.63, 0.6));
lt(S(9, 5) + 0.3, S(9, 7) - 0.2, 'Southern types', 'Not found in local graves', '');
lt(S(9, 10) + 0.3, S(9, 12) - 0.2, 'Chemistry of teeth and bones', 'Two main groups', 'origin unknown for most individuals');
lt(S(9, 12) + 0.3, S(9, 14) - 0.1, 'Ancient DNA · 14 individuals', 'Genetically similar', 'part of the broad central and northern European population');
pin(S(9, 14) + 0.3, S(9, 15) - 0.1, 'NO LACTASE PERSISTENCE', 'could not digest milk as adults', [SX.dna + 1.4, SY + 2.8, -0.4]);
pin(S(9, 15) + 0.2, S(9, 16) + 0.5, 'AT LEAST 2 WOMEN', 'of the 14 studied', [SX.dna - 0.3, SY + 0.4, 1.0]);
// 10
big(S(10, 1) + 0.1, S(10, 3) - 0.2, 'WE DON’T KNOW', '', 'mid');
pin(S(10, 4) + 0.3, S(10, 6) - 0.2, 'CROSSING POINT', 'a route through the valley', [CX - 20, 3, CZ]);
lt(S(10, 6) + 0.2, S(10, 7) - 0.2, 'Theories', 'A raid gone wrong? An invasion stopped?', '');
pin(S(10, 8) + 0.5, S(10, 10) - 0.2, 'COLLAPSE', 'of eastern Mediterranean kingdoms, within a few generations', mp(30, 36.5, 1.2), 'nostem');
// 11
big(S(11, 8) + 0.3, S(11, 10) - 0.2, 'OFTEN CALLED', 'the oldest known battlefield in Europe', 'mid');
big(S(11, 11), S(11, 12) - 0.05, 'NO STONE', '', 'mid'); big(S(11, 12), S(11, 13) - 0.1, 'NO WRITING', '', 'mid');
note(S(11, 2), S(11, 8), 'Reconstruction');
// 12
pin(S(12, 1) + 0.4, S(12, 2) - 0.1, '≈ 1 m OF PEAT', '', [SX.block - 2, SY + 2.1, 2]);
big(S(12, 3), S(12, 4) - 0.05, 'WHO LED THEM?', '', 'mid'); big(S(12, 4), S(12, 5) - 0.05, 'WHO WON?', '', 'mid');

// chapter cards
const cardK = document.getElementById('cardK'), cardT = document.getElementById('cardT'), cardU = document.getElementById('cardU'), card = document.getElementById('card'), title = document.getElementById('title');
const NUMW = ['', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE'];
function overlays(t) {
  const v = new THREE.Vector3();
  let cardA = 0; for (let i = 1; i < CH.length; i++) cardA = Math.max(cardA, seg(t, GAPS[i] + 0.15, 0.5, ease.outCubic) * (1 - seg(t, CT(i) + 1.8, 0.5, ease.inOutSine)));
  for (const L_ of LBL) {
    const a = seg(t, L_.t0, 0.35, ease.outCubic) * (1 - seg(t, L_.t1 - 0.35, 0.35, ease.inOutSine));
    if (a <= 0.001) { L_.el.style.opacity = '0'; continue; }
    let o = L_.type === 'pin' || L_.type === 'note' ? a : a * (1 - cardA);
    if (L_.at) { v.set(...L_.at).project(camera); if (v.z > 1) o = 0; L_.el.style.left = ((v.x + 1) / 2 * 100) + 'vw'; L_.el.style.top = ((1 - v.y) / 2 * 100) + 'vh'; }
    L_.el.style.opacity = String(o);
  }
  for (const c of COUNT) { const k = seg(t, c.l.t0, Math.min(1.6, (c.l.t1 - c.l.t0) * 0.6), ease.outCubic); c.l.el.firstChild.textContent = c.fmt(lerp(c.from, c.to, k)); }
  // chapter card: in the pause before each chapter and a little into it
  let ca = 0;
  for (let i = 1; i < CH.length; i++) {
    const a = seg(t, GAPS[i] + 0.15, 0.5, ease.outCubic) * (1 - seg(t, CT(i) + 1.8, 0.5, ease.inOutSine));
    if (a > 0.001) { ca = a; cardK.textContent = `CHAPTER ${NUMW[i]}`; cardT.textContent = CH[i].title; cardU.style.transform = `scaleX(${seg(t, GAPS[i] + 0.3, 0.9, ease.outCubic)})`; }
  }
  card.style.opacity = String(ca);
  title.style.opacity = String(seg(t, E(0, 15) - 3.2, 0.8, ease.outCubic) * (1 - seg(t, CE(0) + 0.3, 0.5, ease.inOutSine)));
  // dips at cuts and at the very start/end
  let dip = 1 - seg(t, 0, 0.8, ease.outCubic);
  for (const c of CUTS) dip = Math.max(dip, 1 - clamp01(Math.abs(t - c) / 0.22));
  dip = Math.max(dip, seg(t, TOTAL - 2.0, 1.9, ease.inOutSine));
  document.getElementById('dip').style.opacity = String(dip);
  // radiocarbon timeline (chapter 4)
  const tla = seg(t, S(4, 3) + 0.2, 0.5) * (1 - seg(t, S(4, 5) - 0.4, 0.4));
  const tl = document.getElementById('tl'); tl.style.opacity = String(tla);
  if (tla > 0) { const g1 = seg(t, S(4, 3) + 0.5, 1.6, ease.outCubic), g2 = seg(t, S(4, 4), 0.6, ease.outCubic);
    tl.innerHTML = `<rect x="260" y="760" width="1400" height="190" rx="18" fill="rgba(0,0,0,.55)"/>
      <line x1="360" y1="850" x2="${360 + 1200 * g1}" y2="850" stroke="#ffc640" stroke-width="5"/>
      <circle cx="360" cy="850" r="12" fill="#7fe0ff"/><text x="360" y="815" fill="#fff" font-family="IDX" font-size="34" text-anchor="start">CAUSEWAY BUILT</text>
      <text x="360" y="905" fill="#e9dfca" font-family="ISB" font-size="26">much of it more than 500 years before the battle</text>
      <circle cx="1560" cy="850" r="12" fill="#ff6a3a" opacity="${g1 > 0.98 ? 1 : 0}"/><text x="1560" y="815" fill="#fff" font-family="IDX" font-size="34" text-anchor="end" opacity="${g1 > 0.98 ? 1 : 0}">BATTLE · c. 1250 BC</text>
      <text x="1560" y="905" fill="#ffd37a" font-family="ISB" font-size="26" text-anchor="end" opacity="${g2}">parts possibly repaired around this time</text>`; }
}

// ------------------------------------------------------------------ animated state
const era = (t) => keys([[0, 0], [S(0, 12), 0], [S(0, 12) + 3, 1], [CE(0) + 1, 1], [GAPS[1] + 1.1, 0], [S(3, 9) - 0.1, 0], [S(3, 9), 1], [GAPS[4] + 1.1, 1], [GAPS[4] + 1.2, 0], [S(4, 5) - 1, 0], [S(4, 5) + 2, 1], [CE(7) + 1, 1], [GAPS[8] + 1.1, 1], [GAPS[8] + 1.2, 0], [S(9, 7) - 0.1, 0], [S(9, 7), 1], [S(9, 8), 1], [S(10, 3) - 0.1, 1], [S(10, 3), 1], [CE(11), 1], [GAPS[12] + 1.1, 1], [GAPS[12] + 1.2, 0], [S(12, 3) - 0.1, 0], [S(12, 3), 1], [S(12, 6) - 0.1, 1], [S(12, 6), 0]], t, ease.inOutSine);
const dusk = (t) => keys([[0, 0], [S(0, 15) - 0.1, 0], [S(0, 15), 1], [CE(0) + 1, 1], [GAPS[1] + 1.1, 0], [S(6, 5) - 0.1, 0], [S(6, 5), 0.8], [S(6, 8), 0.8], [S(6, 12) - 0.1, 0.8], [S(6, 12), 0.6], [CE(6) + 1, 0.6], [GAPS[7] + 1, 0], [S(10, 10) - 0.1, 0], [S(10, 10), 0.9], [CE(10) + 1, 0.9], [GAPS[11] + 1, 0], [S(11, 7) - 0.1, 0], [S(11, 7), 0.7], [S(11, 13), 0.7], [GAPS[12] + 1.1, 0], [S(12, 6) - 0.1, 0], [S(12, 6), 0.35]], t, ease.inOutSine);
// battle: on screen when the armies are shown; adv = how far the attackers have pushed
const ON = [[S(0, 15), CE(0) + 1.2], [S(4, 12) - 0.3, CE(5) + 1.4], [S(6, 5), S(6, 8)], [S(6, 12), CE(7) + 1.0], [S(7, 4), CE(7) + 1.4], [S(9, 7), S(9, 8)], [S(10, 6), S(10, 7)], [S(11, 2), S(11, 8)], [S(12, 3), S(12, 6)]];
const battleOn = (t) => ON.some(([a, b]) => t >= a && t < b);
const ghostsLike = [[S(0, 15), CE(0) + 1.2], [S(6, 5), S(6, 8)], [S(6, 12), CE(6) + 1.2], [S(11, 7), S(11, 8)]]; // shown as pale ghosts rather than coloured figures
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), VV = new THREE.Vector3(), SC = new THREE.Vector3(), EU = new THREE.Euler();
const rA = rng(101), formA = Array.from({ length: 280 }, () => [rA(), rA(), rA(), rA()]), rB = rng(202), formB = Array.from({ length: 280 }, () => [rB(), rB(), rB(), rB()]);
function battle(t) {
  const on = battleOn(t), ghost = ghostsLike.some(([a, b]) => t >= a && t < b);
  const all = [...P.armyA, ...P.armyB];
  if (!on || ghost) { all.forEach((m) => { m.count = 0; }); P.riders.count = 0; P.arrows.count = 0; }
  // ghost army (pale): the dead at the crossing
  const ga = ghost ? 1 : 0;
  const adv = 0.55 + 0.35 * clamp01((t % 60) / 60);
  if (on && !ghost) {
    P.armyA.forEach((m, k) => { m.count = 70; for (let i = 0; i < 70; i++) { const f = formA[k * 70 + i], row = Math.floor(f[0] * 9), lat = (f[1] - 0.5);
      const x = CX - 6 - row * 1.6 - (1 - adv) * 22 + Math.sin(t * 1.3 + i) * 0.4, z = CZ + lat * (6 + row * 2.2), y = Math.max(W.h(x, z), W.WATER + 0.05) + Math.abs(Math.sin(t * 5 + i * 1.7)) * 0.06;
      M4.compose(VV.set(x, y, z), Q.setFromEuler(EU.set(0, Math.PI / 2 + (f[2] - 0.5) * 0.4, 0)), SC.setScalar(0.95 + f[3] * 0.12)); m.setMatrixAt(i, M4); } m.instanceMatrix.needsUpdate = true; });
    P.armyB.forEach((m, k) => { m.count = 70; for (let i = 0; i < 70; i++) { const f = formB[k * 70 + i], row = Math.floor(f[0] * 8), lat = (f[1] - 0.5);
      const x = CX + 5 + row * 1.5 + (k === 2 ? 6 : 0) + Math.sin(t * 1.1 + i) * 0.3, z = CZ + lat * (14 + row * 2.5), y = Math.max(W.h(x, z), W.WATER + 0.05) + Math.abs(Math.sin(t * 4.6 + i * 1.3)) * 0.05;
      M4.compose(VV.set(x, y, z), Q.setFromEuler(EU.set(0, -Math.PI / 2 + (f[2] - 0.5) * 0.4, 0)), SC.setScalar(0.95 + f[3] * 0.12)); m.setMatrixAt(i, M4); } m.instanceMatrix.needsUpdate = true; });
    P.riders.count = 5; for (let i = 0; i < 5; i++) { const x = CX - 12 - i * 2.8 - (1 - adv) * 22 + Math.sin(t * 0.9 + i) * 0.8, z = CZ + (i - 2) * 4.2;
      M4.compose(VV.set(x, Math.max(W.h(x, z), W.WATER) + Math.abs(Math.sin(t * 3 + i)) * 0.08, z), Q.setFromEuler(EU.set(0, Math.PI / 2, 0)), SC.setScalar(1)); P.riders.setMatrixAt(i, M4); } P.riders.instanceMatrix.needsUpdate = true;
    // arrows: arcs from the archers (east) toward the attackers (west)
    P.arrows.count = 90; for (let i = 0; i < 90; i++) { const per = 2.4, ph = ((t + i * 0.137) % per) / per, x0 = CX + 12 + (i % 7), z0 = CZ + ((i * 37) % 23) - 11.5, x1 = CX - 10 - (i % 11) * 1.4, z1 = z0 * 0.4 + CZ * 0.6 + ((i * 13) % 9) - 4.5;
      const x = lerp(x0, x1, ph), z = lerp(z0, z1, ph), y = 1.6 + Math.sin(ph * Math.PI) * 9, dy = Math.cos(ph * Math.PI) * 9 * Math.PI, dx = x1 - x0;
      M4.lookAt(VV.set(0, 0, 0), new THREE.Vector3(dx, dy, z1 - z0).normalize().negate(), new THREE.Vector3(0, 1, 0)); M4.setPosition(x, y, z); P.arrows.setMatrixAt(i, M4); } P.arrows.instanceMatrix.needsUpdate = true;
  }
  return ga;
}
const GH = rng(303), ghostPos = Array.from({ length: 1200 }, () => [GH(), GH(), GH()]);
function ghosts(t, gArmy) {
  // ~150 pale figures standing on the meadow by the trench (cold open, ch 2); the pale army at the crossing (dusk scenes)
  let n = 0, op = 0;
  const meadow = (a, b) => seg(t, a, 1.2) * (1 - seg(t, b - 0.6, 0.6));
  const m1 = Math.max(meadow(S(0, 9), S(0, 11)), meadow(S(2, 10), S(2, 13)), meadow(S(6, 4), S(6, 5)));
  const small = meadow(S(3, 12), S(3, 13) + 0.6), large = seg(t, S(3, 13), 1.5) * (1 - seg(t, CE(3) + 0.8, 0.8));
  if (m1 > 0.001) { n = 150; op = m1 * 0.75;
    for (let i = 0; i < 150; i++) { const g = ghostPos[i], x = 25 + g[0] * 22, z = 6 + g[1] * 34, y = W.h(x, z) + (1 - m1) * -1.6;
      M4.compose(VV.set(x, y, z), Q.setFromEuler(EU.set(0, -Math.PI / 2 + (g[2] - 0.5), 0)), SC.setScalar(0.95)); P.ghosts.setMatrixAt(i, M4); } }
  else if (gArmy || small > 0.001 || large > 0.001) { n = gArmy ? 600 : Math.round(lerp(24, 900, large)); op = gArmy ? 0.55 : 0.7 * Math.max(small, large);
    for (let i = 0; i < n; i++) { const g = ghostPos[i], side = i % 2 ? 1 : -1, row = Math.floor(g[0] * 14);
      const x = CX + side * (6 + row * 1.7) + (g[2] - 0.5), z = CZ + (g[1] - 0.5) * (18 + row * 4);
      M4.compose(VV.set(x, Math.max(W.h(x, z), W.WATER), z), Q.setFromEuler(EU.set(0, side > 0 ? -Math.PI / 2 : Math.PI / 2, 0)), SC.setScalar(0.95)); P.ghosts.setMatrixAt(i, M4); } }
  P.ghosts.count = n; P.ghostMat.opacity = op; P.ghosts.instanceMatrix.needsUpdate = true;
}
function valleyState(t) {
  const e = era(t), d = dusk(t);
  V.uT.value = t;
  // trees: past forest grows in with the era, today's scatter stays; cows only today
  const setScale = (im, k) => { im.userData.base.forEach(([x, y, z, s, ry], i) => { M4.compose(VV.set(x, y, z), Q.setFromEuler(EU.set(0, ry, 0)), SC.setScalar(Math.max(1e-4, s * k))); im.setMatrixAt(i, M4); }); im.instanceMatrix.needsUpdate = true; };
  if (Math.abs((V._e ?? -1) - e) > 1e-4) { V.trees.past.forEach((im) => setScale(im, e)); V.cows.forEach((im) => setScale(im, 1 - e)); farms.visible = e > 0.5; farms.scale.setScalar(Math.max(1e-4, (e - 0.5) * 2)); V._e = e; }
  // the 1996 walker along the bank
  const wk = clamp01((t - S(0, 1) + 1.2) / 6);
  const wz = FIND[2] - 16 + wk * 14.5, wx = W.xr(wz) + 4.6; V.walker.position.set(wx, W.h(wx, wz), wz); V.walker.rotation.y = 0.0;
  V.walker.visible = (t > S(0, 1) - 1.5 && t < S(0, 3)) || (t > S(1, 4) - 0.5 && t < S(1, 5) + 1);
  if (t > S(1, 4) - 0.5) V.walker.position.set(FIND[0] + 1.2, W.h(FIND[0] + 1.2, FIND[2] + 0.6), FIND[2] + 0.6), (V.walker.rotation.y = -2.2);
  // excavation: bones revealed over time (cold open "three decades", ch 1 "numbers kept rising")
  const rev = Math.max(keys([[0, 1], [S(1, 5), 1], [S(1, 5) + 0.01, 0.05], [S(1, 6) + 1.5, 0.25], [S(1, 12), 0.35], [CE(1), 1]], t, ease.inOutSine), 0);
  const show = t < S(1, 5) || t > CE(1) ? 1 : rev;
  V.boneMeshes.forEach((m) => { m.count = Math.max(1, Math.round(m.instanceMatrix.count * show)); });
  V.spread.count = Math.max(1, Math.round(260 * show));
  V.patchLine.material.opacity = seg(t, S(2, 8) + 0.3, 0.6) * (1 - seg(t, S(2, 10) - 0.5, 0.5));
  V.dig.visible = true;
  // causeway: buried (sunk) before the 2013 survey reveal in ch 4; visible afterwards
  const cRise = t < GAPS[4] ? 1 : seg(t, S(4, 2) - 0.6, 2.4, ease.outCubic);
  V.posts.position.y = -1.3 * (1 - cRise); V.stones.position.y = -0.6 * (1 - cRise);
  const sweep = seg(t, CT(4) + 0.3, S(4, 2) - CT(4), ease.inOutSine);
  V.scan.material.opacity = (t > CT(4) && t < S(4, 2) + 0.4) ? 0.35 * (1 - seg(t, S(4, 2), 0.4)) : 0; V.scan.position.x = V.cx0 - 10 + sweep * 140;
  V.causeLine.material.opacity = seg(t, S(4, 1) + 0.2, 0.6) * (1 - seg(t, S(4, 3) - 0.3, 0.5));
  markers.count = (t > S(4, 7) && t < S(4, 9)) ? Math.round(36 * seg(t, S(4, 7), 1.5)) : 0;
  area460.material.opacity = seg(t, S(6, 2) + 0.2, 0.6) * (1 - seg(t, S(6, 5) - 0.4, 0.4));
  area10x.material.opacity = seg(t, S(6, 3) + 0.2, 0.8) * (1 - seg(t, S(6, 5) - 0.4, 0.4));
  // divers (ch 1, ch 8) with rising bubble rings
  const dv = (t > S(1, 13) - 0.5 && t < S(1, 14) + 0.5) || (t > GAPS[8] && t < S(8, 1)); divers.forEach((d) => { d.visible = dv; });
  bubbles.count = dv ? 12 : 0; if (dv) for (let i = 0; i < 12; i++) { const d = divers[i % 2].position, ph = ((t * 0.6 + i * 0.31) % 1); M4.compose(VV.set(d.x + Math.sin(i) * 0.4, W.WATER + 0.02, d.z + Math.cos(i * 1.3) * 0.5), Q.setFromEuler(EU.set(-Math.PI / 2, 0, 0)), SC.setScalar(0.3 + ph * 1.6)); bubbles.setMatrixAt(i, M4); }
  bubbles.material.opacity = 0.6; bubbles.instanceMatrix.needsUpdate = true;
  // ingots along the causeway (ch 10)
  const ig = t > S(10, 5) && t < S(10, 6); ingots.count = ig ? 10 : 0;
  if (ig) for (let i = 0; i < 10; i++) { const x = V.cx0 + 10 + ((t - S(10, 5)) * 2.2 + i * 6) % 100; M4.makeTranslation(x, Math.max(W.h(x, CZ), 0.4) + 0.2, CZ); ingots.setMatrixAt(i, M4); }
  ingots.instanceMatrix.needsUpdate = true;
  return { e, d };
}
function studioState(t) {
  // skull with the arrowhead glints a little brighter while it is named
  ST.skullArrow.material.emissive = new THREE.Color(0x3a2208).multiplyScalar(seg(t, S(2, 17), 0.5) * (1 - seg(t, S(2, 19), 0.5)) * 2);
  // slow turntable on the three skulls
  [ST.skullA, ST.skullB, ST.skullC].forEach((m, i) => { m.rotation.y = [0, 0.5, -0.5][i] + Math.sin(t * 0.12 + i) * 0.25; });
  // grave goods glow when named
  ST.pots.forEach((o) => { o.scale.setScalar(1 + 0.15 * seg(t, S(2, 5), 0.4) * (1 - seg(t, S(2, 6), 0.4))); });
  // toolkit: the objects come out of the bag one by one (ch 8)
  ST.kit.forEach((it, i) => { const k = seg(t, S(8, 1) + 0.2 + i * 0.06, 0.9, ease.outCubic), b = ST.bag.position, [tx, ty, tz] = it.target;
    it.o.position.set(lerp(b.x, tx, k), lerp(b.y + 0.05, ty, k) + Math.sin(k * Math.PI) * 0.12, lerp(b.z, tz, k)); it.o.rotation.set(it.r[0] * k, it.r[1], it.r[2] + (1 - k) * 2);
    it.o.scale.setScalar(t < S(8, 1) + 0.2 ? 0.0001 : 1); });
  // arrowheads study (ch 9)
  ST.n54.count = Math.max(1, Math.round(54 * seg(t, S(9, 0) + 0.4, 1.8)));
  ST.dots.count = Math.max(1, Math.round(4700 * seg(t, S(9, 1) + 2.0, 2.4, ease.inOutSine)));
  ST.helix.rotation.y = t * 0.4;
  ST.women.material.opacity = seg(t, S(9, 15), 0.5);
  // the peat block: bodies drift in the channel and settle; the peat grows (ch 6), again in ch 11-12
  const dr = seg(t, S(6, 9), 8, ease.inOutSine);
  ST.drift.material.opacity = (t > S(6, 9) - 0.2 && t < S(6, 11)) ? 0.85 * (1 - seg(t, S(6, 10) + 2, 1.5)) : 0;
  for (let i = 0; i < 8; i++) { M4.compose(VV.set(-3.8 + dr * 6.5 + (i % 4) * 0.5, 1.75 - dr * 0.85 + (i % 3) * 0.05, -1.4 + i * 0.4), Q.setFromEuler(EU.set(0, i * 0.7, 0)), SC.setScalar(0.5)); ST.drift.setMatrixAt(i, M4); }
  ST.drift.instanceMatrix.needsUpdate = true;
  const pg = t > S(6, 9) && t < S(6, 12) ? seg(t, S(6, 9) + 3, 6, ease.inOutSine) : 1;
  ST.peatLayer.scale.y = Math.max(0.02, pg); ST.peatLayer.position.y = 0.8 + 0.5 * Math.max(0.02, pg); ST.grassLayer.position.y = 0.85 + pg * 1.0;
  // counting field: 100 with 25 highlighted (ch 2), 150 -> 1,000 -> 5,000 (ch 7)
  let fc = 0;
  if (t > GAPS[7] && t < S(7, 4)) fc = Math.round(keys([[GAPS[7] + 1, 150], [S(7, 1), 150], [S(7, 1) + 2.5, 1000], [S(7, 3), 1000], [S(7, 3) + 2.5, 5000]], t, ease.inOutSine));
  ST.field.count = fc;
}
// colour the 25 of 100 (healed old injuries) by an instance colour
{ const c = new THREE.Color(); ST.field.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(5000 * 3), 3);
  for (let i = 0; i < 5000; i++) { c.set(0xcdbb98); ST.field.setColorAt(i, c); } }
const g100 = new THREE.InstancedMesh(A.ghostFigure(), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7 }), 100); g100.position.y = SY; scene.add(g100);
{ const M = new THREE.Matrix4(); for (let i = 0; i < 100; i++) { M.compose(new THREE.Vector3(SX.grid - 2.7 + (i % 10) * 0.6, 0, -2.7 + Math.floor(i / 10) * 0.6), new THREE.Quaternion(), new THREE.Vector3(0.32, 0.32, 0.32)); g100.setMatrixAt(i, M); } }
const PICK = [3, 7, 12, 18, 21, 26, 34, 38, 41, 45, 50, 57, 59, 63, 66, 72, 75, 79, 83, 86, 88, 91, 94, 97, 99]; // 25 of 100, scattered
function fieldColours(t) { const hi = seg(t, S(2, 21) + 0.4, 0.8); const c = new THREE.Color(), gold = new THREE.Color(0xffb030);
  for (let i = 0; i < 100; i++) { c.set(0xcdbb98); if (PICK.includes(i)) c.lerp(gold, hi); g100.setColorAt(i, c); } g100.instanceColor.needsUpdate = true; g100.visible = ST.G.visible; }
function mapState(t) {
  const pinOn = (name, a, b) => { const k = seg(t, a, 0.5, ease.outBack) * (1 - seg(t, b - 0.3, 0.3)); MP.pins[name].scale.setScalar(Math.max(1e-4, k)); };
  const win = (a, b) => [a, b];
  const tolOn = [[S(0, 14) - 0.3, S(0, 15)], [S(8, 9), S(8, 10)], [S(8, 12) - 0.2, CE(8) + 1.2], [S(9, 4), S(9, 7)], [S(9, 8), S(9, 10)], [S(9, 16), CE(9) + 1.2], [GAPS[10] + 1, S(10, 3)]];
  const inW = (W_) => W_.reduce((m, [a, b]) => Math.max(m, seg(t, a, 0.5, ease.outBack) * (1 - seg(t, b - 0.3, 0.3))), 0);
  MP.pins.tollense.scale.setScalar(Math.max(1e-4, inW(tolOn)));
  MP.pins.berlin.scale.setScalar(Math.max(1e-4, inW([[S(0, 14), S(0, 15)]])));
  const south = inW([[S(0, 14) - 0.3, S(0, 15)], [S(9, 4), S(9, 7)], [S(9, 8), S(9, 10)], [S(9, 16), CE(9) + 1.2], [GAPS[10] + 1, S(10, 3)]]);
  MP.pins.bavaria.scale.setScalar(Math.max(1e-4, south)); MP.pins.moravia.scale.setScalar(Math.max(1e-4, south));
  const kOn = inW([[S(3, 1), S(3, 9)], [S(10, 7), S(10, 10)]]);
  for (const n of ['egypt', 'hattusa', 'mycenae']) MP.pins[n].scale.setScalar(Math.max(1e-4, kOn));
  const draw = Math.max(seg(t, S(0, 14), 2.4, ease.inOutSine) * (t < S(0, 15) ? 1 : 0), seg(t, S(9, 4) + 0.4, 2.4, ease.inOutSine) * (t < S(9, 7) ? 1 : 0),
    (t >= S(9, 8) && t < S(9, 10)) ? seg(t, S(9, 8) + 0.3, 2.0) : 0, (t >= S(9, 16) && t < CE(9) + 1.2) ? 1 : 0, (t >= GAPS[10] + 1 && t < S(10, 3)) ? 1 : 0,
    (t >= S(8, 12) && t < CE(8) + 1.2) ? seg(t, S(8, 12) + 0.3, 2.5) * 0.5 : 0);
  MP.routes.forEach((m) => { m.geometry.setDrawRange(0, Math.floor(m.geometry.index.count * draw / 3) * 3); });
  MP.veil.material.opacity = 0.55 * seg(t, S(3, 5), 0.8) * (t < S(3, 9) ? 1 : 0);
  const kg = (a) => seg(t, a, 0.6) * (t < S(3, 9) ? 1 : 0);
  MP.kingdoms.egypt.material.opacity = Math.max(kg(S(3, 2)), (t > S(10, 7) && t < S(10, 10)) ? 1 - 0.85 * seg(t, S(10, 8) + 0.5, 3) : 0);
  MP.kingdoms.hittite.material.opacity = Math.max(kg(S(3, 3)), (t > S(10, 7) && t < S(10, 10)) ? 1 - 0.9 * seg(t, S(10, 8) + 0.8, 3) : 0);
  MP.kingdoms.mycenae.material.opacity = Math.max(kg(S(3, 4)), (t > S(10, 7) && t < S(10, 10)) ? 1 - 0.9 * seg(t, S(10, 8) + 1.1, 3) : 0);
}

// shadow camera, snapped to its own texels so shadows never swim while the camera moves
const LDIR = { valley: new THREE.Vector3(-0.55, 0.62, -0.56).normalize(), dusk: new THREE.Vector3(-0.8, 0.28, -0.52).normalize(), studio: new THREE.Vector3(-0.45, 0.8, 0.4).normalize(), map: new THREE.Vector3(-0.4, 0.85, 0.35).normalize() };
function placeSun(focus, size, dir) {
  const fwd = dir.clone().negate(), up = Math.abs(fwd.y) > 0.99 ? new THREE.Vector3(0, 0, 1) : new THREE.Vector3(0, 1, 0);
  const right = new THREE.Vector3().crossVectors(fwd, up).normalize(), up2 = new THREE.Vector3().crossVectors(right, fwd).normalize();
  const sz = Math.pow(1.25, Math.round(Math.log(size) / Math.log(1.25))), texel = (2 * sz) / 2048;
  const a = Math.round(focus.dot(right) / texel) * texel, b = Math.round(focus.dot(up2) / texel) * texel, c = focus.dot(fwd);
  const f = right.multiplyScalar(a).add(up2.multiplyScalar(b)).add(fwd.clone().multiplyScalar(c));
  sun.target.position.copy(f); sun.position.copy(f).addScaledVector(dir, 400);
  const sc = sun.shadow.camera; if (sc.right !== sz) { sc.left = -sz; sc.right = sz; sc.top = sz; sc.bottom = -sz; sc.near = 1; sc.far = 900; sc.updateProjectionMatrix(); }
}

const fogC = new THREE.Color(), cA = new THREE.Color(), cB = new THREE.Color();
scene.fog = new THREE.Fog(0xd9d2bd, 60, 600);
function update(t) {
  const cam = camAt(t);
  if (cam.p.y > -1000) cam.p.y = Math.max(cam.p.y, Math.max(W.h(cam.p.x, cam.p.z), W.WATER) + 0.25); // never inside the ground
  const QC = new URLSearchParams(location.search).get('cam'); if (QC) { const q = QC.split(',').map(Number); cam.p.set(q[0], q[1], q[2]); cam.l.set(q[3], q[4], q[5]); cam.fov = q[6] || cam.fov; }
  camera.position.copy(cam.p); camera.lookAt(cam.l); if (camera.fov !== cam.fov) { camera.fov = cam.fov; camera.updateProjectionMatrix(); } camera.updateMatrixWorld(true);
  const zone = cam.p.y < -3000 ? 'map' : cam.p.y < -1000 ? 'studio' : 'valley';
  const { e, d } = valleyState(t); studioState(t); fieldColours(t); mapState(t);
  const gArmy = battle(t); ghosts(t, gArmy);
  sky.visible = zone === 'valley'; sky.position.copy(camera.position);
  const dist = cam.p.distanceTo(cam.l);
  if (zone === 'valley') {
    scene.environment = envSky; scene.environmentIntensity = lerp(0.9, 0.45, d);
    skyU.top.value.set(0x5d86b8).lerp(cA.set(0x3a3e62), d); skyU.hor.value.set(0xd9d2bd).lerp(cB.set(0xe8a070), d); skyU.glow.value.set(0xffe2a8).lerp(cA.set(0xff9a4a), d);
    const dir = LDIR.valley.clone().lerp(LDIR.dusk, d).normalize(); skyU.sun.value.copy(dir);
    sun.color.set(0xfff0d8).lerp(cA.set(0xffa766), d); sun.intensity = lerp(2.7, 2.0, d); hemi.intensity = lerp(0.75, 0.45, d); hemi.color.set(0xdfe8f0).lerp(cA.set(0xb0a0c0), d);
    fogC.copy(skyU.hor.value); scene.fog.color.copy(fogC); scene.fog.near = Math.max(30, dist * 1.4); scene.fog.far = Math.max(380, dist * 6); scene.background = fogC;
    renderer.toneMappingExposure = lerp(1.0, 0.95, d); rim.intensity = 0;
    placeSun(cam.l.clone(), cam.sh, dir);
  } else if (zone === 'studio') {
    scene.environment = envRoom; scene.environmentIntensity = 0.35; scene.background = cA.set(0x0f0b08); scene.fog.color.set(0x0f0b08); scene.fog.near = dist * 2.5 + 4; scene.fog.far = dist * 7 + 30;
    sun.color.set(0xffe6c4); sun.intensity = 3.0; hemi.intensity = 0.25; hemi.color.set(0xffffff); rim.intensity = 1.4; rim.position.copy(cam.l).add(new THREE.Vector3(3, 2, -5)); rim.target.position.copy(cam.l);
    renderer.toneMappingExposure = 1.0; placeSun(cam.l.clone(), cam.sh, LDIR.studio);
  } else {
    scene.environment = envRoom; scene.environmentIntensity = 0.5; scene.background = cA.set(0x0e0c0a); scene.fog.color.set(0x0e0c0a); scene.fog.near = dist * 2 + 10; scene.fog.far = dist * 5 + 60;
    sun.color.set(0xfff2dc); sun.intensity = 2.0; hemi.intensity = 0.8; hemi.color.set(0xffffff); rim.intensity = 0; renderer.toneMappingExposure = 1.0;
    placeSun(cam.l.clone(), cam.sh, LDIR.map);
  }
  V.G.visible = zone === 'valley'; P.G.visible = zone === 'valley'; ST.G.visible = zone === 'studio'; MP.G.visible = zone === 'map';
  overlays(t);
  if (new URLSearchParams(location.search).has('clean')) { OV.style.display = 'none'; ['card', 'title', 'dip', 'tl'].forEach((id) => { document.getElementById(id).style.display = 'none'; }); }
}

window.__keys = KEYS; window.__cuts = CUTS; window.__on = ON; window.__dbg = () => ({ cam: camera.position.toArray().map((x) => +x.toFixed(1)), farmsVis: farms.visible, fs: farms.scale.x, f0: farms.children[0].position.toArray().map((x) => +x.toFixed(1)), n: farms.children.length });
await document.fonts.ready;
await Promise.all(['IDB', 'IDX', 'ISB', 'CIN'].map((f) => document.fonts.load(`20px ${f}`)));
await MP.texReady;
installTimeline({ duration: TOTAL, update, render: stage.render });
