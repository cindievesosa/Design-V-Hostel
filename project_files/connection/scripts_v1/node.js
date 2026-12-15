// Four-way glulam beam-column node, grid 4/D, Floor 4 (+36 ft). Units: inches. z up.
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
const LOWER = EXP ? 34 : 44;          // lower column shown below beam soffit
const UPPER = EXP ? 30 : 40;          // upper column shown above splice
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
const M = EXP ? {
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
if (EXP) M.col = M.wood;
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
function cylGeo(r, a, b, axis) { // cylinder from point a to b
  let A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
  if (!EXP) { const d = B.clone().sub(A).normalize().multiplyScalar(0.04); A.sub(d); B.add(d); }
  { const d = B.clone().sub(A).normalize(), p = d.clone().cross(camDir).normalize().multiplyScalar(r * 0.995);
    SIL.push([A.clone().add(p), B.clone().add(p), A.clone().sub(p), B.clone().sub(p)]); }
  const g = new THREE.CylinderGeometry(r, r, A.distanceTo(B), 28);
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
  const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = !EXP; p.g.add(m);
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
const KZ0 = BZ0 + 1, KZ1 = -1;       // knife plate in beam: 1 in cover top and bottom
const KIN = 9;                       // knife plate length into each beam
const k = 0.03;                      // tiny offset so kerf strips read on faces

// lower column: solid below the node, four quarter posts around the cruciform slot
const lc = part('lower column', [0, 0, 0]);
add(lc, boxGeo(-h, h, -h, h, BZ0 - LOWER, EXP ? BZ0 : 0), M.col);
if (EXP) for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
  const a = sx < 0 ? [-h, -T / 2] : [T / 2, h], b = sy < 0 ? [-h, -T / 2] : [T / 2, h];
  add(lc, boxGeo(a[0], a[1], b[0], b[1], BZ0, 0), M.col);
}
// column dowels (through the column, across the slot plates)
const colDowY = part('column dowels y', [0, -22, 0]);
for (const x of [-3, 3]) for (const z of [-9, -3]) add(colDowY, cylGeo(DOW / 2, [x, -h, z], [x, h, z]), M.steel);
const colDowX = part('column dowels x', [22, 0, 0]);
for (const y of [-3, 3]) for (const z of [-6]) add(colDowX, cylGeo(DOW / 2, [-h, y, z], [h, y, z]), M.steel);

// steel hub: cruciform knife plates (full column depth in the column, 10 in deep in the beams) + cap plate
const HUB_UP = 30;
const hub = part('hub', [0, 0, HUB_UP]);
const cross = [[-h - KIN, KZ0], [-h, KZ0], [-h, BZ0], [h, BZ0], [h, KZ0], [h + KIN, KZ0], [h + KIN, KZ1], [h, KZ1], [h, 0], [-h, 0], [-h, KZ1], [-h - KIN, KZ1]];
add(hub, plateGeo(cross, 'x', T), M.plate);
add(hub, plateGeo(cross, 'y', T), M.plate);
add(hub, boxGeo(-PL / 2, PL / 2, -PL / 2, PL / 2, 0, CAP), M.plate);

// beams: E, W, N, S. Each with a vertical end slot and a 3x2 dowel grid.
const beamDefs = [
  { n: 'E', ax: 0, s: 1 }, { n: 'W', ax: 0, s: -1 }, { n: 'N', ax: 1, s: 1 }, { n: 'S', ax: 1, s: -1 },
];
const BEAM_OUT = 34, DOW_OUT = 18;
for (const b of beamDefs) {
  const off = [0, 0, 0]; off[b.ax] = b.s * BEAM_OUT;
  const bp = part('beam ' + b.n, off);
  const a0 = h, a1 = h + BEAM_L;
  const r = b.s > 0 ? [a0, a1] : [-a1, -a0];
  const geo = b.ax === 0 ? boxGeo(r[0], r[1], -BEAM_W / 2, BEAM_W / 2, BZ0, 0, 0) : boxGeo(-BEAM_W / 2, BEAM_W / 2, r[0], r[1], BZ0, 0, 1);
  add(bp, geo, b.ax === 0 ? M.wood : M.wood);
  // slot mouth on the beam end face (seen only in the exploded view)
  if (EXP) {
    const e = b.s * (h - k);
    const sg = b.ax === 0 ? boxGeo(e - 0.01, e + 0.01, -T / 2 - 0.05, T / 2 + 0.05, KZ0 - 0.25, KZ1 + 0.25) : boxGeo(-T / 2 - 0.05, T / 2 + 0.05, e - 0.01, e + 0.01, KZ0 - 0.25, KZ1 + 0.25);
    add(bp, sg, M.slot, false);
  }
  // dowels across the beam, 3 rows x 2 columns, through the knife plate
  const dOff = [...off];
  if (b.ax === 0) dOff[1] -= DOW_OUT; else dOff[0] += DOW_OUT;
  const dp = part('beam dowels ' + b.n, dOff);
  for (const along of [h + 3, h + 7]) for (const z of [-9, -6, -3]) {
    const c = b.s * along;
    add(dp, b.ax === 0 ? cylGeo(DOW / 2, [c, -BEAM_W / 2, z], [c, BEAM_W / 2, z]) : cylGeo(DOW / 2, [-BEAM_W / 2, c, z], [BEAM_W / 2, c, z]), M.steel);
  }
}

// T-plate (base plate + vertical knife plate) for the upper column splice
const TP_UP = 52;
const tp = part('T-plate', [0, 0, TP_UP]);
const Z1 = CAP, Z2 = 2 * CAP;           // T base plate z
add(tp, boxGeo(-PL / 2, PL / 2, -PL / 2, PL / 2, Z1, Z2), M.plate);
add(tp, plateGeo([[-h, Z2], [h, Z2], [h, Z2 + 10], [-h, Z2 + 10]], 'x', T), M.plate);

// upper column on the T-plate: slotted bottom (two half posts) + solid above
const UC_UP = 92;
const uc = part('upper column', [0, 0, UC_UP]);
if (EXP) {
  add(uc, boxGeo(-h, h, -h, -T / 2, Z2, Z2 + 10.25), M.col);
  add(uc, boxGeo(-h, h, T / 2, h, Z2, Z2 + 10.25), M.col);
  add(uc, boxGeo(-h, h, -h, h, Z2 + 10.25, Z2 + UPPER), M.col);
} else add(uc, boxGeo(-h, h, -h, h, Z2, Z2 + UPPER), M.col);
const ucd = part('upper column dowels', [0, -18, UC_UP]);
for (const x of [-3.5, 0, 3.5]) for (const z of [3.5, 6.5, 9.5]) add(ucd, cylGeo(DOW / 2, [x, -h, Z2 + z], [x, h, Z2 + z]), M.steel);

// splice bolts: 4 x 7/8 in through T base + cap plate at the corners (outside the beams), nut + washer below
const BOLT_UP = 20, NUT_DN = HUB_UP - 8;
const bolts = part('bolts', [0, 0, TP_UP + BOLT_UP]);
const nuts = part('nuts', [0, 0, NUT_DN]);
const bc = PL / 2 - 1.1;
for (const x of [-bc, bc]) for (const y of [-bc, bc]) {
  add(bolts, hexGeo(BOLT * 0.82, Z2, Z2 + 0.55, x, y), M.steel, true, 20);
  add(bolts, cylGeo(BOLT / 2, [x, y, Z2], [x, y, -1.6]), M.steel, true, 40);
  add(nuts, cylGeo(BOLT * 0.95, [x, y, -0.12], [x, y, 0]), M.steel, true, 40);
  add(nuts, hexGeo(BOLT * 0.82, -0.85, -0.12, x, y), M.steel, true, 20);
}

// kerf lines on the column faces where the plates sit (assembled + exploded)
const kerf = (p, geo) => add(p, geo, M.slot, false);
for (const s of [-1, 1]) {
  kerf(lc, boxGeo(s * h - 0.01 + s * k, s * h + 0.01 + s * k, -T / 2, T / 2, BZ0, 0));
  kerf(lc, boxGeo(-T / 2, T / 2, s * h - 0.01 + s * k, s * h + 0.01 + s * k, BZ0, 0));
  kerf(uc, boxGeo(s * h - 0.01 + s * k, s * h + 0.01 + s * k, -T / 2, T / 2, Z2, Z2 + 10.25));
}
if (EXP) { // open slot on the lower column top + under the upper column
  kerf(lc, boxGeo(-h, h, -T / 2, T / 2, -0.01 + k, 0.01 + k));
  kerf(lc, boxGeo(-T / 2, T / 2, -h, h, -0.01 + k, 0.01 + k));
  kerf(uc, boxGeo(-h, h, -T / 2, T / 2, Z2 - 0.01 - k, Z2 + 0.01 - k));
}

// ---------- scene ----------
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xffffff);
for (const p of parts) { if (EXP) p.g.position.set(...p.offset); scene.add(p.g); }

// arrows (exploded only): open-V heads, thin black lines, drawn over the parts
if (EXP) {
  const segs = [];
  const arrow = (from, to, head = 2.4) => {
    const A = new THREE.Vector3(...from), B = new THREE.Vector3(...to), d = B.clone().sub(A).normalize();
    let p = d.clone().cross(camDir); if (p.length() < 0.2) p = new THREE.Vector3(1, 1, 0).normalize(); p.normalize();
    const back = B.clone().addScaledVector(d, -head);
    segs.push(A, B, B, back.clone().addScaledVector(p, head * 0.55), B, back.clone().addScaledVector(p, -head * 0.55));
  };
  const B0 = h + BEAM_OUT;
  arrow([B0 - 2, 0, 4], [B0 - 18, 0, 4]);
  arrow([-B0 + 2, 0, 4], [-B0 + 18, 0, 4]);
  arrow([0, B0 - 2, 4], [0, B0 - 18, 4]);
  arrow([0, -B0 + 2, 4], [0, -B0 + 18, 4]);
  arrow([-h - KIN - 4, 0, HUB_UP - 9], [-h - KIN - 4, 0, 3]);           // hub drops in
  arrow([PL / 2 + 3, -PL / 2 - 3, TP_UP - 3], [PL / 2 + 3, -PL / 2 - 3, HUB_UP + 4]);   // T-plate onto cap
  arrow([bc + 2.6, bc, TP_UP + BOLT_UP - 1], [bc + 2.6, bc, TP_UP + 4]);  // bolts down
  arrow([bc + 2.6, bc, NUT_DN - 4], [bc + 2.6, bc, NUT_DN + 5]);          // nuts up
  arrow([-PL / 2 - 3, -PL / 2 - 3, UC_UP - 2], [-PL / 2 - 3, -PL / 2 - 3, TP_UP + 14]); // upper column down
  arrow([0, -h - 30, -15], [0, -h - 6, -15]);     // column dowels (y)
  arrow([h + 30, 0, -15], [h + 6, 0, -15]);       // column dowels (x)
  arrow([B0 + 5, -h - 22, -15], [B0 + 5, -h - 4, -15]);
  arrow([-B0 - 5, -h - 22, -15], [-B0 - 5, -h - 4, -15]);
  arrow([h + 22, B0 + 5, -15], [h + 4, B0 + 5, -15]);
  arrow([h + 22, -B0 - 5, -15], [h + 4, -B0 - 5, -15]);
  arrow([0, -h - 22, UC_UP + Z2 + 0.5], [0, -h - 4, UC_UP + Z2 + 0.5]);
  const g = new LineSegmentsGeometry().setPositions(segs.flatMap(v => v.toArray()));
  const lm = new LineMaterial({ color: 0x000000, linewidth: 3.0 * S, depthTest: false }); lm.resolution.set(W, H);
  const L = new LineSegments2(g, lm); L.renderOrder = 10; scene.add(L);
}

// lights (assembled)
if (!EXP) {
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d2c8, 1.55));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-60, -90, 160); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.radius = 3;
  Object.assign(sun.shadow.camera, { left: -120, right: 120, top: 120, bottom: -120, near: 1, far: 500 });
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.55); fill.position.set(120, -40, 40); scene.add(fill);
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
Object.assign(cam, { left: cx - hw, right: cx + hw, top: cy + hh, bottom: cy - hh }); cam.updateProjectionMatrix();

const ren = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
ren.setSize(W, H); ren.setPixelRatio(1);
ren.shadowMap.enabled = !EXP; ren.shadowMap.type = THREE.PCFSoftShadowMap;
ren.outputColorSpace = THREE.SRGBColorSpace; ren.toneMapping = THREE.NoToneMapping;
document.body.appendChild(ren.domElement);
ren.render(scene, cam);
window.DONE = true;
