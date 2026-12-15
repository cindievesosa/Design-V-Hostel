// Four-way glulam beam-column node, grid 4/D, Floor 4 (+36 ft). Units: inches. z up.
// v2: continuous column, concealed knife plates only (no cap / T-plate / bolts).
// Origin = column centre at top of beams (floor level, before the 8 in deck).
import * as THREE from 'three';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';

const P = new URLSearchParams(location.search);
const MODE = P.get('mode') || 'assembled';   // assembled | exploded
const W = +P.get('w') || 3000, H = +P.get('h') || 3000;
const EXP = MODE === 'exploded';
const S = EXP ? W / 1200 : W / 1500;   // line-weight scale with output size

// ---------- dimensions ----------
const COL = 12, BEAM_W = 12, BEAM_D = 12;
const BEAM_L = EXP ? 40 : 54;         // beam stub length shown from column face
const LOWER = EXP ? 30 : 40;          // column shown below beam soffit
const UPPER = EXP ? 30 : 40;          // column shown above beam top
const T = 0.5;                        // knife plate thickness (1/2 in)
const CAP = 0.75;                     // cap plate + T-plate base thickness (3/4 in)
const PL = 16;                        // splice plate size 16x16
const DOW = 0.75;                     // 3/4 in steel dowels
const BOLT = 0.875;                   // 7/8 in bolts

// ---------- materials ----------
function woodTex(hex, seed) {
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d'); g.fillStyle = hex; g.fillRect(0, 0, 1024, 1024);
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 520; i++) {           // grain streaks along u
    const y = r() * 1024, a = 0.03 + r() * 0.07, dark = r() < 0.7;
    g.strokeStyle = dark ? `rgba(120,95,65,${a})` : `rgba(255,250,240,${a})`;
    g.lineWidth = 0.6 + r() * 2.2; g.beginPath();
    const amp = r() * 5, f = 0.004 + r() * 0.01, ph = r() * 6;
    for (let x = -10; x <= 1034; x += 16) { const yy = y + amp * Math.sin(x * f + ph); x < 0 ? g.moveTo(x, yy) : g.lineTo(x, yy); }
    g.stroke();
  }
  for (let i = 0; i < 9000; i++) {          // speckles
    const x = r() * 1024, y = r() * 1024, rad = 0.4 + r() * 1.3;
    g.fillStyle = r() < 0.8 ? `rgba(90,70,45,${0.12 + r() * 0.25})` : `rgba(255,255,255,${0.2 + r() * 0.3})`;
    g.beginPath(); g.ellipse(x, y, rad * 1.8, rad, 0, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function dotTex() {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#000';
  for (let y = 0; y < 256; y += 16) for (let x = 0; x < 256; x += 16) {
    const ox = (y / 16) % 2 ? 8 : 0; g.beginPath(); g.arc(x + ox + 4, y + 4, 1.9, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}
const COLOR = new URLSearchParams(location.search).get('pass') === 'color';   // v5 callout: colour, wood grain + shadows in both views
const M = EXP && !COLOR ? {
  wood: new THREE.MeshBasicMaterial({ color: 0xffffff, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }),
  col: null,
  plate: new THREE.MeshBasicMaterial({ map: dotTex(), polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }),
  steel: new THREE.MeshBasicMaterial({ color: 0xffffff, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }),
  slot: new THREE.MeshBasicMaterial({ color: 0x111111 }),
} : {
  wood: new THREE.MeshStandardMaterial({ map: woodTex('#DDD1BF', 7), roughness: 0.85, metalness: 0 }),
  col: new THREE.MeshStandardMaterial({ map: woodTex('#C9B79F', 11), roughness: 0.85, metalness: 0 }),
  plate: new THREE.MeshStandardMaterial({ color: 0x2b2c2e, roughness: 0.45, metalness: 0.55 }),
  steel: new THREE.MeshStandardMaterial({ color: 0x36373a, roughness: 0.4, metalness: 0.6 }),
  slot: new THREE.MeshStandardMaterial({ color: 0x232325, roughness: 0.5, metalness: 0.4 }),
};
if (EXP && !COLOR) M.col = M.wood;
if (P.get('white')) {   // v6 callout (Cindi 08:52): white fill, keep the grain texture + shadows
  M.wood = new THREE.MeshStandardMaterial({ map: woodTex('#FFFFFF', 7), roughness: 0.85, metalness: 0 });
  M.col = new THREE.MeshStandardMaterial({ map: woodTex('#FFFFFF', 11), roughness: 0.85, metalness: 0 });
  M.plate = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0 });
  M.steel = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0 });
  M.slot = new THREE.MeshStandardMaterial({ color: 0x9a9a9a, roughness: 0.6, metalness: 0 });
}
const LINE_DARK = EXP ? 0x000000 : 0x3a3328;

// ---------- geometry helpers ----------
const GRAIN = 30; // inches per texture tile
function worldUV(geo, axis) { // axis: 0 x,1 y,2 z (grain direction)
  geo.computeVertexNormals();
  const p = geo.attributes.position, n = geo.attributes.normal, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const v = [p.getX(i), p.getY(i), p.getZ(i)], nn = [Math.abs(n.getX(i)), Math.abs(n.getY(i)), Math.abs(n.getZ(i))];
    const na = nn.indexOf(Math.max(...nn));
    let a = [0, 1, 2].filter(k => k !== na);
    if (a.includes(axis)) a = [axis, a.find(k => k !== axis)];
    uv.setXY(i, v[a[0]] / GRAIN, v[a[1]] / GRAIN);
  }
  return geo;
}
function boxGeo(x0, x1, y0, y1, z0, z1, axis = 2) {
  const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0);
  g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  return worldUV(g, axis);
}
const camDir = new THREE.Vector3(1, -1.25, 0.95).normalize();
const SIL = [];
function cylGeo(r, a, b, seg = 28) { // cylinder from point a to b
  let A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
  if (!EXP) { const d = B.clone().sub(A).normalize().multiplyScalar(0.04); A.sub(d); B.add(d); }
  { const d = B.clone().sub(A).normalize(), p = d.clone().cross(camDir).normalize().multiplyScalar(r * 0.995);
    SIL.push([A.clone().add(p), B.clone().add(p), A.clone().sub(p), B.clone().sub(p)]); }
  const g = new THREE.CylinderGeometry(r, r, A.distanceTo(B), seg);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
  g.applyQuaternion(q); g.translate(...A.clone().add(B).multiplyScalar(0.5).toArray()); return g;
}
function hexGeo(r, z0, z1, x, y) {
  const g = new THREE.CylinderGeometry(r, r, z1 - z0, 6); g.rotateX(Math.PI / 2); g.rotateZ(Math.PI / 6);
  g.translate(x, y, (z0 + z1) / 2); return g;
}
function plateGeo(pts, along, thick) { // pts in (u,z); along: 'x'|'y'; extruded thickness centred on 0
  const s = new THREE.Shape(pts.map(([u, z]) => new THREE.Vector2(u, z)));
  const g = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: false });
  g.translate(0, 0, -thick / 2);
  // local (x=u, y=z, z=thickness) -> world
  const m = new THREE.Matrix4();
  if (along === 'x') m.set(1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1);
  else m.set(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1);
  g.applyMatrix4(m); return worldUV(g, along === 'x' ? 0 : 1);
}

// ---------- parts ----------
// each part: {meshes:[...], offset:[x,y,z] for exploded view}
const parts = [];
function part(name, offset) { const p = { name, g: new THREE.Group(), offset }; parts.push(p); return p; }
function add(p, geo, mat, edges = true, thresh = 30) {
  if (SIL.length) {
    const pts = SIL.splice(0).flatMap(q => q.flatMap(v => v.toArray()));
    const lg = new LineSegmentsGeometry().setPositions(pts);
    const lm = new LineMaterial({ color: LINE_DARK, linewidth: (EXP ? 2.0 : 1.2) * S, transparent: !EXP, opacity: EXP ? 1 : 0.55 });
    lm.resolution.set(W, H); const L = new LineSegments2(lg, lm); L.renderOrder = 1; p.g.add(L);
  }
  const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = !EXP || COLOR; p.g.add(m);
  if (edges) {
    const e = new THREE.EdgesGeometry(geo, thresh);
    const lg = new LineSegmentsGeometry().fromEdgesGeometry(e);
    const lm = new LineMaterial({ color: LINE_DARK, linewidth: (EXP ? 2.6 : 1.4) * S, transparent: !EXP, opacity: EXP ? 1 : 0.55 });
    lm.resolution.set(W, H); p.g.add(new LineSegments2(lg, lm));
  }
  return m;
}
const h = COL / 2;
const BZ0 = -BEAM_D;                 // beam soffit
const KIN = 9;                       // knife plate length into each beam
const PUP = 6, PDN = BZ0 - 6;        // plates run 6 in above and below the beams inside the column
const k = 0.03;                      // tiny offset so kerf strips read on faces
const ZC0 = BZ0 - LOWER, ZC1 = UPPER;

// continuous column (no splice). Exploded: slotted so the slot mouths read.
const col = part('column', [0, 0, 0]);
add(col, boxGeo(-h, h, -h, h, ZC0, ZC1), M.col);

// concealed knife plates: one through-plate E-W (full column width), two half plates N and S stopping at it.
// In the column they run 6 in above + below the beams (edges show on the column faces);
// in each beam they are full depth, 9 in long, in a slot open top + bottom (thin edge shows on the beam top).
const EXPF = +(new URLSearchParams(location.search).get("expf") || 0.5);   // v5 callout (Cindi 08:45): explode 50% less distance
const PX_OUT = EXP ? 36 * EXPF : 0, PY_OUT = EXP ? 36 * EXPF : 0, CD_OUT = 16 * EXPF, BEAM_OUT = 72 * EXPF, DOW_OUT = 18 * EXPF;
const xPlate = part('E-W through plate', [-PX_OUT, 0, 0]); const plateParts = { x: xPlate };
add(xPlate, plateGeo([[-h - KIN, BZ0], [-h, BZ0], [-h, PDN], [h, PDN], [h, BZ0], [h + KIN, BZ0], [h + KIN, 0], [h, 0], [h, PUP], [-h, PUP], [-h, 0], [-h - KIN, 0]], 'x', T), M.plate);
for (const s of [-1, 1]) {
  const yp = part('half plate ' + (s > 0 ? 'N' : 'S'), [0, s * PY_OUT, 0]); plateParts[s > 0 ? 'N' : 'S'] = yp;
  const a = T / 2 + 0.01, pts = [[a, PDN], [h, PDN], [h, BZ0], [h + KIN, BZ0], [h + KIN, 0], [h, 0], [h, PUP], [a, PUP]];
  add(yp, plateGeo(pts.map(([u, z]) => [s * u, z]), 'y', T), M.plate);
}

// column dowels: y-direction pins the through plate, x-direction pins both half plates. Rows above, at, and below the beams.
// ---- fasteners: 3/4 in bolts (hex head + washer, washer + nut + thread end) and 3/4 in dowels ----
const BD = 0.75, HEXR = 0.65, HEADH = 0.47, WR = 0.875, WT = 0.16, NUTH = 0.66, PROJ = 0.4;
const V = a => new THREE.Vector3(...a);
function bolt(pb, pn, A, B) { // head bears on face point A, nut on face point B
  A = V(A); B = V(B); const d = B.clone().sub(A).normalize(), at = (P, t) => P.clone().addScaledVector(d, t).toArray();
  add(pb, cylGeo(HEXR, at(A, -WT - HEADH), at(A, -WT), 6), M.steel, true, 20);   // hex head
  add(pb, cylGeo(WR, at(A, -WT), at(A, 0.0)), M.steel, true, 40);                // washer
  add(pb, cylGeo(BD / 2, at(A, -WT), at(B, WT + NUTH + PROJ), 20), M.steel, true, 40); // shank
  if (EXP) for (const t of [0.12, 0.24, 0.36]) add(pb, cylGeo(BD / 2 + 0.02, at(B, WT + NUTH + PROJ - t - 0.01), at(B, WT + NUTH + PROJ - t + 0.01), 20), M.steel, true, 40); // thread lines
  add(pn, cylGeo(WR, at(B, 0.0), at(B, WT)), M.steel, true, 40);                 // washer
  add(pn, cylGeo(HEXR, at(B, WT), at(B, WT + NUTH), 6), M.steel, true, 20);       // nut
}
const holes = [];   // [plate key, x, y, z, axis] drilled holes in the plates (exploded view)
const NUT_OUT = 10 * EXPF;
const cbY = part('column bolts y', [0, -CD_OUT, 0]), cnY = part('column nuts y', [0, NUT_OUT, 0]);
const cdY = part('column dowels y', [0, -CD_OUT, 0]);
for (const x of [-3, 3]) for (const z of [4.5, -9, -3, PDN + 1.5]) {
  if (z > 0 || z < BZ0) bolt(cbY, cnY, [x, -h, z], [x, h, z]); else add(cdY, cylGeo(DOW / 2, [x, -h, z], [x, h, z]), M.steel);
  holes.push(['x', x, 0, z, 1]);
}
const cbX = part('column bolts x', [CD_OUT, 0, 0]), cnX = part('column nuts x', [-NUT_OUT, 0, 0]);
const cdX = part('column dowels x', [CD_OUT, 0, 0]);
for (const y of [-3, 3]) for (const z of [2, -7.5, -4.5, PDN + 4]) {
  if (z > 0 || z < BZ0) bolt(cbX, cnX, [h, y, z], [-h, y, z]); else add(cdX, cylGeo(DOW / 2, [-h, y, z], [h, y, z]), M.steel);
  holes.push([y > 0 ? 'N' : 'S', 0, y, z, 0]);
}

// beams with end slots + 3x2 dowels through the plate
const beamDefs = [{ n: 'E', ax: 0, s: 1 }, { n: 'W', ax: 0, s: -1 }, { n: 'N', ax: 1, s: 1 }, { n: 'S', ax: 1, s: -1 }];
for (const b of beamDefs) {
  const off = [0, 0, 0]; off[b.ax] = b.s * BEAM_OUT;
  const bp = part('beam ' + b.n, off);
  const r = b.s > 0 ? [h, h + BEAM_L] : [-h - BEAM_L, -h];
  add(bp, b.ax === 0 ? boxGeo(r[0], r[1], -BEAM_W / 2, BEAM_W / 2, BZ0, 0, 0) : boxGeo(-BEAM_W / 2, BEAM_W / 2, r[0], r[1], BZ0, 0, 1), M.wood);
  // slot: thin dark strip on the top (and the end face in the exploded view)
  const e0 = b.s * h, e1 = b.s * (h + KIN), lo = Math.min(e0, e1), hi = Math.max(e0, e1);
  const top = b.ax === 0 ? boxGeo(lo, hi, -T / 2, T / 2, -0.01 + k, 0.01 + k) : boxGeo(-T / 2, T / 2, lo, hi, -0.01 + k, 0.01 + k);
  add(bp, top, M.slot, false);
  if (EXP) {
    const e = b.s * (h - k);
    add(bp, b.ax === 0 ? boxGeo(e - 0.01, e + 0.01, -T / 2, T / 2, BZ0, 0) : boxGeo(-T / 2, T / 2, e - 0.01, e + 0.01, BZ0, 0), M.slot, false);
  }
  const dOff = [...off]; if (b.ax === 0) dOff[1] -= DOW_OUT; else dOff[0] += DOW_OUT;
  const dp = part('beam dowels ' + b.n, dOff);
  const nOff = [...off]; if (b.ax === 0) nOff[1] += NUT_OUT; else nOff[0] -= NUT_OUT;
  const bb = part('beam bolts ' + b.n, dOff), bn = part('beam nuts ' + b.n, nOff);
  for (const along of [h + 3, h + 7]) for (const z of [-9, -6, -3]) {
    const c = b.s * along, W2 = BEAM_W / 2;
    const [A, B] = b.ax === 0 ? [[c, -W2, z], [c, W2, z]] : [[W2, c, z], [-W2, c, z]];
    if (z === -6) add(dp, cylGeo(DOW / 2, A, B), M.steel); else bolt(bb, bn, A, B);
    holes.push(b.ax === 0 ? ['x', c, 0, z, 1] : [b.s > 0 ? 'N' : 'S', 0, c, z, 0]);
  }
}

// plate edges on the column faces, above and below the beams (the slot mouths)
for (const s of [-1, 1]) for (const [z0, z1] of [[0, PUP], [PDN, BZ0]]) {
  add(col, boxGeo(s * (h + k) - 0.01, s * (h + k) + 0.01, -T / 2, T / 2, z0, z1), M.slot, false);
  add(col, boxGeo(-T / 2, T / 2, s * (h + k) - 0.01, s * (h + k) + 0.01, z0, z1), M.slot, false);
}
if (EXP) for (const s of [-1, 1]) {  // slot mouths behind the beams too
  add(col, boxGeo(s * (h + k) - 0.01, s * (h + k) + 0.01, -T / 2, T / 2, BZ0, 0), M.slot, false);
  add(col, boxGeo(-T / 2, T / 2, s * (h + k) - 0.01, s * (h + k) + 0.01, BZ0, 0), M.slot, false);
}

if (EXP) for (const [key, x, y, z, ax] of holes) { // drilled holes through the plates
  const a = [x, y, z], b = [x, y, z]; a[ax] -= T / 2 + 0.02; b[ax] += T / 2 + 0.02;
  add(plateParts[key], cylGeo(0.42, a, b, 24), M.steel, true, 40);
}
// ---------- scene ----------
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xffffff);
for (const p of parts) { if (EXP) p.g.position.set(...p.offset); scene.add(p.g); }

if (EXP) {
  const segs = [];
  const arrow = (from, to, head = 2.6) => {
    const B = new THREE.Vector3(...to), A = new THREE.Vector3(...from).lerp(B, 0.5), d = B.clone().sub(A).normalize(); // arrows at 50% length (v3)
    let p = d.clone().cross(camDir); if (p.length() < 0.2) p = new THREE.Vector3(1, 1, 0).normalize(); p.normalize();
    const back = B.clone().addScaledVector(d, -head);
    segs.push(A, B, B, back.clone().addScaledVector(p, head * 0.55), B, back.clone().addScaledVector(p, -head * 0.55));
  };
  const B0 = h + BEAM_OUT;
  const gap = (a, b, z, ax, f0 = 0.2, f1 = 0.8) => { // arrow in the gap between coordinate a and b along axis ax
    const p = t => { const v = [0, 0, z]; v[ax] = a + (b - a) * t; return v; }; arrow(p(f0), p(f1)); };
  for (const s of [-1, 1]) {
    gap(s * B0, s * (h + KIN + (s < 0 ? PX_OUT : 0)), 3, 0, 0.05, 0.45);       // E/W beams
    gap(s * B0, s * (h + KIN + PY_OUT), 3, 1, 0.1, 0.75);                       // N/S beams
    gap(s * (h + PY_OUT), s * h, PUP + 3, 1, 0.1, 0.85);                        // half plates
  }
  gap(-h - PX_OUT, -h, PUP + 3, 0, 0.1, 0.85);                                  // through plate
  arrow([0, -h - CD_OUT - 9, PDN - 4], [0, -h - 1, PDN - 4]);                   // column dowels
  arrow([h + CD_OUT + 9, 0, PDN - 4], [h + 1, 0, PDN - 4]);
  arrow([B0 + 5, -h - DOW_OUT - 4, -15], [B0 + 5, -h - 2, -15]);               // beam dowels
  arrow([-B0 - 5, -h - DOW_OUT - 4, -15], [-B0 - 5, -h - 2, -15]);
  arrow([h + DOW_OUT + 4, B0 + 5, -15], [h + 2, B0 + 5, -15]);
  arrow([h + DOW_OUT + 4, -B0 - 5, -15], [h + 2, -B0 - 5, -15]);
  const g = new LineSegmentsGeometry().setPositions(segs.flatMap(v => v.toArray()));
  const lm = new LineMaterial({ color: 0x000000, linewidth: 3.0 * S, depthTest: false }); lm.resolution.set(W, H);
  const L = new LineSegments2(g, lm); L.renderOrder = 10; scene.add(L);
}

// lights (assembled; exploded too in the colour pass)
if (!EXP || COLOR) {
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d2c8, 1.55));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-60, -90, 160); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.radius = 3;
  Object.assign(sun.shadow.camera, { left: -120, right: 120, top: 120, bottom: -120, near: 1, far: 500 });
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.55); fill.position.set(120, -40, 40); scene.add(fill);
}

// ---- v4 callout passes (Cindi: black + white, silhouettes 50% heavier than inside lines, bolts + plates very thin) ----
const PASS = P.get('pass') || '';
window.KINDS = [];
if (PASS) {
  const kindOf = m => (m === M.plate || m === M.slot) ? 'plate' : m === M.steel ? 'steel' : 'timber';
  if (PASS === 'color') scene.traverse(o => { if (o.isLineSegments2) o.visible = false; });
  const white = new THREE.MeshBasicMaterial({ color: 0xffffff, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 });
  if (PASS !== 'color') scene.traverse(o => {
    if (o.isMesh && !o.isLineSegments2) {
      const k = kindOf(o.material); window.KINDS.push(k); const id = window.KINDS.length;
      o.castShadow = o.receiveShadow = false;
      if (PASS === 'arrows') o.visible = false;
      o.material = PASS === 'id' ? new THREE.MeshBasicMaterial({ color: new THREE.Color((id >> 16 & 255) / 255, (id >> 8 & 255) / 255, (id & 255) / 255) }) : white;
    } else if (o.isLineSegments2) { window.NL = (window.NL||0)+1;
      if (PASS === 'id' || (PASS === 'arrows' && o.renderOrder !== 10)) o.visible = false;
      else { o.material.color.set(0x000000); o.material.linewidth = 1.0; o.material.transparent = false; o.material.opacity = 1; o.material.depthTest = o.renderOrder !== 10; }
    } else if (o.isLight) o.visible = false;
  });
}
// orthographic axon camera fitted to the model
const box = new THREE.Box3().setFromObject(scene);
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, -2000, 2000);
cam.up.set(0, 0, 1);
const ctr = box.getCenter(new THREE.Vector3());
cam.position.copy(ctr).addScaledVector(camDir, 400); cam.lookAt(ctr); cam.updateMatrixWorld();
let mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9;
scene.traverse(o => {
  if (!o.isMesh) return; const pa = o.geometry.attributes.position; const v = new THREE.Vector3();
  for (let i = 0; i < pa.count; i += 3) { v.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld).applyMatrix4(cam.matrixWorldInverse); mnx = Math.min(mnx, v.x); mxx = Math.max(mxx, v.x); mny = Math.min(mny, v.y); mxy = Math.max(mxy, v.y); }
});
const pad = 1.07, cx = (mnx + mxx) / 2, cy = (mny + mxy) / 2;
let hw = (mxx - mnx) / 2 * pad, hh = (mxy - mny) / 2 * pad;
if (hw / hh > W / H) hh = hw * H / W; else hw = hh * W / H;
if (P.get('scale')) { hw = W / 2 / +P.get('scale'); hh = H / 2 / +P.get('scale'); }   // v5: fixed px per inch so both views share one scale
window.SCALE = W / 2 / hw; window.FIT = [mnx, mxx, mny, mxy];
Object.assign(cam, { left: cx - hw, right: cx + hw, top: cy + hh, bottom: cy - hh }); cam.updateProjectionMatrix();

const ren = new THREE.WebGLRenderer({ antialias: !PASS, preserveDrawingBuffer: true });
ren.setSize(W, H); ren.setPixelRatio(1);
ren.shadowMap.enabled = (!EXP && !PASS) || COLOR; ren.shadowMap.type = THREE.PCFSoftShadowMap;
ren.outputColorSpace = PASS === 'id' ? THREE.LinearSRGBColorSpace : THREE.SRGBColorSpace; ren.toneMapping = THREE.NoToneMapping;
document.body.appendChild(ren.domElement);
ren.render(scene, cam);
window.DONE = true;
