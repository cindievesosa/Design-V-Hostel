# v38 geometry audit + clean (Cindi, 7 Dec: "weird intersections and overlaps ... run an audit so all the geometry is clean in
# both the section and the 3d model. Prioritize timber structure (beams + columns), units, platforms + floor surfaces, roofs.")
# in: v9.pkl (dump.py of Hostel_Whole_Building_v9.3dm) + extra.pkl (stair cores, curtain wall, PV)
# out: clean.pkl (watertight solids, overlaps resolved), audit_v2.json, Geometry_Audit_v2.md
import pickle, json, collections, numpy as np, manifold3d as m3, shapely.affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union
from style import *
LIFT = 0.667
GX = [795.5, 825.5, 845.5, 865.5, 885.5, 905.5, 925.5, 955.5]; GY = [-11.45, 9.55, 30.55, 49.55, 68.55, 87.55]
def gref(x, y):
    px = x + 877; i = int(np.argmin([abs(px - g) for g in GX])); j = int(np.argmin([abs(y - g) for g in GY]))
    return f"{i+1}/{'ABCDEF'[j]}"
FLOOR = lambda z: 'F%d' % (1 + int(np.clip(np.floor((z + 1.0) / 12), 0, 4)))

# ---------------------------------------------------------------- 1. load + the section edits already agreed with Cindi (v21-v37)
V9 = pickle.load(open('v9.pkl', 'rb')); EX = pickle.load(open('extra.pkl', 'rb'))
D = [d for d in V9 if not d['layer'].startswith('09') and 'Fire stairs' not in d['layer'] and 'Elevators' not in d['layer']
     and not NOFURN(d['layer']) and not XBEAM(d)] + EX
ELEV = [d for d in V9 if 'Elevators' in d['layer']]
for d in D:   # bridges sit ON TOP of the beams; units + PV move up with them (v21)
    if d['layer'][:2] in ('07', '08', '12'): d['V'] = d['V'].copy(); d['V'][:, 2] += LIFT
D = [d for d in D if not (d['layer'][:2] in ('04', '05') and 'polycarbonate' in d['layer'].split('::')[-1] and (lambda e: min(e[0], e[1]) < 0.4 and max(e[0], e[1]) < 4.0 and e[2] < 6)(d['V'].max(0) - d['V'].min(0)))]
for d in D:
    if d['layer'][:2] in ('04', '05') and 'polycarbonate' in d['layer'].split('::')[-1]: d['color'] = '#8e9da7'
GL = collections.defaultdict(list)   # v36: room glass walls -> open the polycarbonate + CLT in front of them (now a clean boolean opening)
for d in D:
    if d['layer'].endswith('glass + doors') and d['color'].lower() == '#aac8d7': GL[d['layer'].rsplit('::', 1)[0]].append((d['V'].min(0), d['V'].max(0)))
for d in D:   # v31: room doors to the outer face
    if d['layer'].endswith('glass + doors') and d['color'].lower() == '#b08456':
        lo = d['V'].min(0); hi = d['V'].max(0); e = hi - lo; d['V'] = d['V'].copy()
        if e[1] < 0.4 and abs(lo[1] - 45.0) < 0.3: d['V'][:, 1] += 0.6
        if e[0] < 0.4 and abs(lo[0] - 13.8) < 0.3: d['V'][:, 0] -= 0.45
        d['layer'] = d['layer'].replace('glass + doors', 'DOOR')

for d in D:   # v39 (Cindi screenshot): lobby timber roof plate sat at +13.0-13.25, above the F2 platform top (+12.67) and was cut
    # along its length as a floating bar -> one 8 in CLT slab flush with the F2 platform (+12.0 to +12.67), on the beams
    if 'Timber Roof' in d['layer'] and d['V'][:, 2].min() > 12.9:
        d['V'] = d['V'].copy(); d['V'][:, 2] = np.where(d['V'][:, 2] > 13.1, 12.0 + LIFT, 12.0); d['layer'] = d['layer'].replace('Timber Roof', 'Timber Roof slab (flush with F2 platform)')
LOBJ = [d for d in V9 if XBEAM(d)]   # lobby roof joists: kept in the model (not drawn in the section), dropped 1 ft to sit between the beams under the slab
for d in LOBJ: d['V'] = d['V'].copy(); d['V'][:, 2] -= 1.0
def isbox(V):
    lo = V.min(0); hi = V.max(0); return bool(np.all(np.isclose(V, lo, atol=2e-3) | np.isclose(V, hi, atol=2e-3)))
def cube(lo, hi): return m3.Manifold.cube(tuple(float(v) for v in hi - lo)).translate(tuple(float(v) for v in lo))
def to_man(d):
    V = d['V']
    if isbox(V): return cube(V.min(0), V.max(0))
    Vr = np.round(V.astype(np.float64), 4); U, inv = np.unique(Vr, axis=0, return_inverse=True); F = inv.reshape(-1)[d['F']]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    try:
        M = m3.Manifold(m3.Mesh(vert_properties=U.astype(np.float32), tri_verts=F.astype(np.uint32)))
        if M.status() == m3.Error.NoError and not M.is_empty() and M.volume() > 1e-6: return M
    except Exception: pass
    return None
ADD = lambda L: m3.Manifold.batch_boolean(L, m3.OpType.Add) if len(L) > 1 else L[0]
class Bag:   # a set of solids with bounding boxes, so a subtraction only touches the pieces that can overlap
    def __init__(s, L=()): s.L = [(m, *s.bb(m)) for m in L if m is not None and not m.is_empty()]
    @staticmethod
    def bb(m): b = m.bounding_box(); return np.array(b[:3]), np.array(b[3:])
    def __add__(s, o): r = Bag(); r.L = s.L + o.L; return r
    def near(s, m):
        lo, hi = s.bb(m); return [x for x, a, b in s.L if np.all(a < hi - 1e-6) and np.all(b > lo + 1e-6)]
def SUB(M, bag):
    if M is None or M.is_empty(): return M
    L = bag.near(M); return M - ADD(L) if L else M
def ISECT(M, bag):
    L = bag.near(M); return sum((M ^ x).volume() for x in L)

# ---------------------------------------------------------------- 2. classify
for i, d in enumerate(D):
    d['id'] = i; col, op, kind = remap(d['layer'], d['color']); L = d['layer']; FL = L.lower()
    lo = d['V'].min(0); hi = d['V'].max(0); e = hi - lo; d['lo'] = lo; d['hi'] = hi
    if kind == 'struct': col, kind = ('#C9B79F', 'column') if e[2] > max(e[0], e[1]) else ('#DDD1BF', 'beam')
    if kind == 'deck': col = '#EEE8DF'
    if FL[:2] in ('10', '11') or 'furniture' in FL or 'reception' in FL or 'bed' in FL.split('::')[-1]:
        if kind in ('grey', 'dark', 'wood'): col, kind = ('#E3D9C8', 'furnwood') if kind == 'wood' else ('#FFFFFF', 'furn')
    d['col'], d['op'], d['kind'] = col, op, kind
    p = L.split('::')
    if L.startswith('02'): a = 'STRUCT'
    elif L.startswith('07'): a = 'DECK::' + FLOOR(lo[2])
    elif L.startswith('08') and 'shell' in p[-1]: a = 'UNIT::' + p[2]
    elif L.startswith('08') or L.startswith('10') or (L.startswith('06') and ('books' in L or 'furniture' in L)) or (L.startswith('11') and 'planting' not in L and 'soil' not in L): a = 'FURN'
    elif L[:2] in ('04', '05') and not L.startswith('04b'): a = 'ROOM::' + p[1]
    elif L.startswith('04b'): a = 'LOBBY'
    elif L.startswith('06'): a = 'LIBRARY'
    elif L.startswith('12'): a = 'PV'
    elif L.startswith('03') or L.startswith('13'): a = 'CORE::' + ('W' if lo[0] < 0 else 'E')
    elif L.startswith('01'): a = 'RUIN'
    else: a = 'MISC'
    d['asm'] = a
A = collections.defaultdict(list)
for d in D: A[d['asm']].append(d)
UNIT_TOP = {a: max(d['hi'][2] for d in L) for a, L in A.items() if a.startswith('UNIT')}
for a, L in A.items():
    for d in L:
        d['part'] = 'roof' if (a.startswith('UNIT') and d['lo'][2] >= UNIT_TOP[a] - 1.05 and d['op'] >= 1) else 'body'
        if a in ('LOBBY', 'LIBRARY') and ('roof' in d['layer'].lower()): d['part'] = 'roof'
        if a.startswith('CORE') and 'shaft' in d['layer'] and d['hi'][2] - d['lo'][2] < 1.0 and d['lo'][2] > 50: d['part'] = 'roof'

# ---------------------------------------------------------------- 3. audit (before): exact box overlaps, duplicates, flush seams
AUD = collections.OrderedDict(); ISS = []
PRI = [d for d in D if d['asm'].split('::')[0] in ('STRUCT', 'DECK', 'UNIT', 'ROOM', 'PV', 'CORE', 'LOBBY', 'LIBRARY')]
lo = np.array([d['lo'] for d in PRI]); hi = np.array([d['hi'] for d in PRI]); box_ = np.array([isbox(d['V']) for d in PRI])
cat = lambda d: ('Columns' if d['kind'] == 'column' else 'Beams') if d['asm'] == 'STRUCT' else ('Roofs' if d['part'] == 'roof' or d['asm'] == 'PV' else {'DECK': 'Platforms', 'UNIT': 'Units', 'ROOM': 'Rooms F1-F2', 'CORE': 'Cores', 'LOBBY': 'Rooms F1-F2', 'LIBRARY': 'Rooms F1-F2'}[d['asm'].split('::')[0]])
C = collections.Counter(); VOL = collections.Counter(); SEAM = collections.Counter(); DUP = collections.Counter(); EX_ = collections.defaultdict(list)
n = len(PRI)
for i in range(n):
    o = np.minimum(hi[i], hi[i + 1:]) - np.maximum(lo[i], lo[i + 1:])
    j = np.nonzero(np.all(o > -1e-3, axis=1))[0] + i + 1
    for jj in j:
        a, b = PRI[i], PRI[jj]; oo = o[jj - i - 1]; v = float(np.prod(np.clip(oo, 0, None)))
        if not (box_[i] and box_[jj]):   # decks / non-box: AABB only flags candidates; exact check later for the cross-category ones
            if a['asm'] == b['asm']: continue
            if v < 1e-3: continue
            ma, mb = to_man(a), to_man(b)
            v = (ma ^ mb).volume() if (ma is not None and mb is not None) else 0.0
            if v < 1e-3: continue
        ca, cb = cat(a), cat(b); key = tuple(sorted((ca, cb))) if a['asm'] != b['asm'] else (ca, 'same piece')
        if np.allclose(a['lo'], b['lo'], atol=2e-3) and np.allclose(a['hi'], b['hi'], atol=2e-3): DUP[ca] += 1; continue
        if v > 1e-4: C[key] += 1; VOL[key] += v; EX_[key].append((v, a, b))
        elif a['col'] == b['col'] and (oo > 1e-3).sum() == 2: SEAM[ca] += 1   # flush contact of two same-colour pieces = a seam line on the surface
AUD['objects_checked'] = n
AUD['duplicates'] = dict(DUP); AUD['flush_seams'] = dict(SEAM)
AUD['overlaps'] = {f'{k[0]} x {k[1]}': dict(count=C[k], volume_cuft=round(VOL[k], 2)) for k in sorted(C, key=lambda k: -C[k])}
def where(a, b):
    lo_ = np.maximum(a['lo'], b['lo']); hi_ = np.minimum(a['hi'], b['hi']); c = (lo_ + hi_) / 2
    return f"{FLOOR(c[2])} at grid {gref(c[0], c[1])}"
AUD['overlap_examples'] = {f'{k[0]} x {k[1]}': [f"{where(a, b)}: {a['layer'].split('::')[-1][:28]} / {b['layer'].split('::')[-1][:28]} ({v:.2f} cu ft)" for v, a, b in sorted(EX_[k], key=lambda t: -t[0])[:4]] for k in C}

# timber frame specifics: column stacks, beams that don't bear on a column, beam crossings
cols = [d for d in A['STRUCT'] if d['kind'] == 'column']; beams = [d for d in A['STRUCT'] if d['kind'] == 'beam']
stk = collections.defaultdict(list)
for d in cols: stk[(round(float(d['lo'][0]), 2), round(float(d['lo'][1]), 2))].append(d)
gaps = 0; olap = 0
for k, L in stk.items():
    L.sort(key=lambda d: d['lo'][2])
    for a, b in zip(L[:-1], L[1:]):
        if b['lo'][2] - a['hi'][2] > 0.01: gaps += 1
        if b['lo'][2] - a['hi'][2] < -0.01: olap += 1
AUD['timber'] = dict(columns=len(cols), column_lines=len(stk), stacked_segment_joints=sum(len(L) - 1 for L in stk.values()), stack_gaps=gaps, stack_overlaps=olap, beams=len(beams))
cl_ = np.array([d['lo'] for d in cols]); ch_ = np.array([d['hi'] for d in cols]); SNAP = []
for d in beams:   # every beam should run column face to column face; snap ends that stop short, overshoot or sit inside a column
    ax = 0 if (d['hi'] - d['lo'])[0] > (d['hi'] - d['lo'])[1] else 1; o = 1 - ax; c = (d['lo'] + d['hi']) / 2
    on = (np.abs((cl_[:, o] + ch_[:, o]) / 2 - c[o]) < 0.3) & (cl_[:, 2] <= d['lo'][2] + 0.01) & (ch_[:, 2] >= d['hi'][2] - 0.01)
    a0, b0 = d['lo'][ax], d['hi'][ax]; a1, b1 = a0, b0
    st = [x for x in ch_[on, ax] if a0 - 1.5 <= x <= a0 + 1.6]; en = [x for x in cl_[on, ax] if b0 - 2.1 <= x <= b0 + 1.5]
    if st: a1 = min(st, key=lambda x: abs(x - a0))
    if en: b1 = min(en, key=lambda x: abs(x - b0))
    if abs(a1 - a0) > 0.02 or abs(b1 - b0) > 0.02:
        SNAP.append(f"{FLOOR(d['lo'][2])} beam on grid {gref(*c[:2])}: ends {a0 + (877 if ax == 0 else 0):.2f}-{b0 + (877 if ax == 0 else 0):.2f} -> {a1 + (877 if ax == 0 else 0):.2f}-{b1 + (877 if ax == 0 else 0):.2f}")
        d['lo'] = d['lo'].copy(); d['hi'] = d['hi'].copy(); d['lo'][ax] = a1; d['hi'][ax] = b1; d['V'] = np.array([[x, y, z] for x in (d['lo'][0], d['hi'][0]) for y in (d['lo'][1], d['hi'][1]) for z in (d['lo'][2], d['hi'][2])], np.float32)
AUD['timber']['beams_snapped_to_column_faces'] = SNAP
# ---------------------------------------------------------------- 4. clean: build solids, resolve overlaps by hierarchy
OUT = []
def emit(M, d0, layer, col, op, kind, grp, part='body', src=None, noview=False):
    if M is None or M.is_empty() or M.volume() < 1e-5: return
    mm = M.to_mesh(); V = np.asarray(mm.vert_properties, np.float32)[:, :3]; F = np.asarray(mm.tri_verts, np.int32)
    OUT.append(dict(layer=layer, col=col, op=op, kind=kind, grp=grp, part=part, V=V, F=F, solid=True, src=src or [], noview=noview))
def emit_raw(d, grp):
    OUT.append(dict(layer=d['layer'], col=d['col'], op=d['op'], kind=d['kind'], grp=grp, part=d.get('part', 'body'), V=d['V'], F=d['F'], solid=False, src=[d['id']]))
# 4a columns: each stack = one continuous column (no joints at the floors); concrete pier + spread footing under every ground column
COLM = []; FOUND = []
for k, L in stk.items():
    z0 = min(d['lo'][2] for d in L); z1 = max(d['hi'][2] for d in L); lo_ = L[0]['lo'].copy(); hi_ = L[0]['hi'].copy(); lo_[2] = z0; hi_[2] = z1
    COLM.append(cube(lo_, hi_)); c = (lo_ + hi_) / 2
    if z0 < 0.05:
        FOUND.append((c[0], c[1]))
        emit(cube(np.array([c[0] - 0.656, c[1] - 0.656, -3.5]), np.array([c[0] + 0.656, c[1] + 0.656, 0.0])), None, '14 FOUNDATIONS (v38)::concrete piers', '#E2E4E7', 1, 'found', 'Structure/Foundations')
        emit(cube(np.array([c[0] - 1.6875, c[1] - 1.6875, -5.0]), np.array([c[0] + 1.6875, c[1] + 1.6875, -3.5])), None, '14 FOUNDATIONS (v38)::spread footings', '#E2E4E7', 1, 'found', 'Structure/Foundations')
COL = ADD(COLM); COLB = Bag(COLM)
emit(COL, None, '02 STRUCTURE (mass timber columns + beams)::columns', '#C9B79F', 1, 'column', 'Structure/Columns', src=[d['id'] for d in cols])
# 4b cores (concrete): stair shafts + new hollow elevator shafts (v9 had solid boxes) with door openings to the platforms
SILL = [0.0, 12 + LIFT, 24 + LIFT, 36 + LIFT, 48 + LIFT]; ZTOP = 59.26; PIT = -5.0; T = 0.5
ELV = []
for d in ELEV:
    (x0, y0, _), (x1, y1, _) = d['V'].min(0), d['V'].max(0); west = x0 < 0
    W = []
    W += [cube(np.array([x0, y0, PIT - 0.67]), np.array([x1, y0 + T, ZTOP])), cube(np.array([x0, y1 - T, PIT - 0.67]), np.array([x1, y1, ZTOP]))]
    W += [cube(np.array([x0, y0, PIT - 0.67]), np.array([x1, y1, PIT])), cube(np.array([x0, y0, ZTOP - 0.5]), np.array([x1, y1, ZTOP]))]
    lx = (x0, x0 + T) if west else (x1 - T, x1); bx = (x1 - T, x1) if west else (x0, x0 + T)
    W.append(cube(np.array([bx[0], y0, PIT - 0.67]), np.array([bx[1], y1, ZTOP])))
    land = cube(np.array([lx[0], y0, PIT - 0.67]), np.array([lx[1], y1, ZTOP])); yc = (y0 + y1) / 2
    for s in SILL: land = land - cube(np.array([lx[0] - 0.1, yc - 1.75, s]), np.array([lx[1] + 0.1, yc + 1.75, s + 7.0]))
    W.append(land)
    ELV.append(dict(x0=float(x0), x1=float(x1), y0=float(y0), y1=float(y1), west=bool(west)))
    A['CORE::' + ('W' if west else 'E')].append(dict(id=-1, layer='03 CORES (concrete stairs + elevators)::Elevator shafts (hollow, v38)', man=ADD(W), col='#E2E4E7', op=1, kind='core', part='body', lo=np.array([x0, y0, PIT]), hi=np.array([x1, y1, ZTOP])))
json.dump(dict(shafts=ELV, sills=SILL, top=ZTOP, pit=PIT), open('elevators.json', 'w'))
CORES = []; RTOP = 58.59   # underside of the core roof slab
CWO = {}   # v39 (Cindi): full-height glass on the east (grid C) face of both stair cores - open the concrete wall behind the curtain wall
for a in ('CORE::W', 'CORE::E'):
    for d in A[a]:
        if 'CURTAIN' in d['layer']:
            d['V'] = d['V'].copy(); d['V'][:, 2] = np.minimum(d['V'][:, 2], RTOP)
            if d['kind'] == 'glass': CWO[a] = cube(np.array([d['lo'][0], 30.3, 0.0]), np.array([d['hi'][0], 31.3, RTOP]))
AUD['stair_core_glazing'] = {a: 'grid C wall opened x %.2f-%.2f, z 0-%.2f for the curtain wall' % (b.bounding_box()[0] + 877, b.bounding_box()[3] + 877, RTOP) for a, b in CWO.items()}
for a in ('CORE::W', 'CORE::E'):
    G = collections.defaultdict(list)
    for d in A[a]:
        if d['kind'] in ('stair',) or d['op'] < 1 or 'mullion' in d['layer'] or 'CURTAIN' in d['layer']: emit_raw(d, 'Cores'); continue
        M = d.get('man') or to_man(d)
        if M is None: emit_raw(d, 'Cores'); continue
        G[(d['col'], d['kind'], d['part'], d['layer'] if 'Elevator' in d['layer'] else '03 CORES (concrete stairs + elevators)::Fire stair shaft')].append(M)
    for (c, k, p, l), L in G.items():
        M = SUB(ADD(L), COLB)
        if 'Fire stair shaft' in l and p != 'roof' and a in CWO: M = M - CWO[a]
        CORES.append(M); emit(M, None, l, c, 1, 'core', 'Roofs' if p == 'roof' else 'Cores', p)
CORE = ADD(CORES); COREB = Bag(CORES)
# v41 (Cindi): railings on the fire stairs - well-side guard (top rail 3'-0" over the nosing line, 2 mid rails, posts ~4 ft) + wall handrail 2'-10"
RAILS = []
def bar(p0, p1, t):   # square bar between two points
    h = t / 2; return m3.Manifold.batch_hull([cube(np.array(p0) - h, np.array(p0) + h), cube(np.array(p1) - h, np.array(p1) + h)])
for a in ('CORE::W', 'CORE::E'):
    for d in A[a]:
        if 'Fire stair flights' not in d['layer']: continue
        V = d['V']; lo = V.min(0); hi = V.max(0)
        if hi[1] - lo[1] < 8: continue   # landings
        up_neg = V[V[:, 1] < lo[1] + 0.3][:, 2].max() > V[V[:, 1] > hi[1] - 0.3][:, 2].max()
        zt = float(hi[2]); zb = zt - 6.0
        ya, yb = (hi[1], lo[1]) if up_neg else (lo[1], hi[1])   # bottom -> top of the flight
        cx = (lo[0] + hi[0]) / 2; ccore = np.mean([e['lo'][0] + e['hi'][0] for e in A[a] if 'Fire stair shaft' in e['layer']]) / 2
        well = hi[0] - 0.1 if cx < ccore else lo[0] + 0.1; wall = lo[0] + 0.22 if cx < ccore else hi[0] - 0.22
        for dz in (3.0, 2.0, 1.0):
            RAILS.append(bar((well, ya, zb + dz), (well, yb, zt + dz), 0.15 if dz == 3.0 else 0.08))
        n = int(np.ceil(abs(yb - ya) / 4.0))
        for t in np.linspace(0, 1, n + 1):
            y_ = ya + (yb - ya) * t; z_ = zb + 6.0 * t; RAILS.append(cube(np.array([well - 0.06, y_ - 0.06, z_]), np.array([well + 0.06, y_ + 0.06, z_ + 3.0])))
        RAILS.append(bar((wall, ya, zb + 2.83), (wall, yb, zt + 2.83), 0.12))
import os
if RAILS and os.environ.get('STAIR_RAILS', '0') == '1':   # v70 (Erickson 8 Dec): stair railings removed from the section (STAIR_RAILS=1 restores)
    RM = ADD(RAILS); emit(RM, None, '03 CORES (concrete stairs + elevators)::Stair railings (steel)', '#6E767F', 1, 'rail', 'Cores')
    AUD['stair_railings'] = f'{len(RAILS)} rail/post pieces on {sum(1 for a in ("CORE::W", "CORE::E") for d in A[a] if "Fire stair flights" in d["layer"] and np.ptp(d["V"][:, 1]) > 8)} flights'

# 4c beams: one timber frame - beams stop at the column faces and at the cores, crossing beams merged (no overlapping ends)
_sh = [d for d in D if 'Fire stair shaft' in d['layer']]
CFOOT = [cube(np.array([min(d['lo'][0] for d in g), min(d['lo'][1] for d in g), -6]), np.array([max(d['hi'][0] for d in g), max(d['hi'][1] for d in g), 70])) for g in ([d for d in _sh if d['lo'][0] < 0], [d for d in _sh if d['lo'][0] > 0])]
CFOOT = Bag(CFOOT + [cube(np.array([e['x0'], e['y0'], -6]), np.array([e['x1'], e['y1'], 70])) for e in ELV])
BMS = [to_man(d) for d in beams]; BM0 = ADD(BMS); BM = SUB(SUB(BM0, COLB), CFOOT)
AUD['timber']['beam_volume_removed_inside_columns_and_cores_cuft'] = round(BM0.volume() - BM.volume(), 2)
emit(BM, None, '02 STRUCTURE (mass timber columns + beams)::beams', '#DDD1BF', 1, 'beam', 'Structure/Beams', src=[d['id'] for d in beams])
STRUCTB = COLB + Bag(BMS) + COREB + CFOOT
# 4d units: per unit, pieces of one material merged into one solid (no seams), materials resolved by priority, structure wins
PRIO = {'door': 0, 'mullion': 1, 'glass': 2, 'skin': 3, 'pv': 4, 'wood': 5, 'poly': 6, 'grey': 7, 'dark': 8, 'deck': 9}
UNITS = []; ROOMS = []
def assembly(a, grp_body, sub_struct, extra_cut=None):
    G = collections.defaultdict(list); raw = 0
    for d in A[a]:
        M = to_man(d)
        if M is None: emit_raw(d, grp_body); raw += 1; continue
        if extra_cut is not None and d['kind'] in ('poly', 'wood', 'grey') and ('polycarbonate' in d['layer'].split('::')[-1] or 'CLT' in d['layer'].split('::')[-1]): M = M - extra_cut
        G[(d['part'], PRIO.get(d['kind'], 9), d['col'], d['op'], d['kind'])].append((M, d))
    acc = None; mine = []
    for key in sorted(G, key=lambda k: (k[0] != 'roof', k[1], k[2])):
        part, _, c, op, k = key; M = SUB(ADD([m for m, _ in G[key]]), sub_struct)
        if acc is not None and op >= 1: M = M - acc
        if op >= 1: acc = M if acc is None else ADD([acc, M]); mine.append(M)
        lay = G[key][0][1]['layer']
        emit(M, None, lay, c, op, k, ('Roofs' if part == 'roof' else grp_body), part, src=[d['id'] for _, d in G[key]])
    return ADD(mine) if mine else None
for a in sorted(A):
    if a.startswith('UNIT::'):
        u = assembly(a, 'Units', STRUCTB + Bag(UNITS))
        if u is not None: UNITS.append(u)
UNITB = Bag(UNITS)
for a in sorted(A):
    if a.startswith('ROOM::'):
        cut = None
        room = A[a][0]['layer'].split('::')[0] + '::' + a.split('::')[1]
        ops = [cube(lo_ - np.where(hi_ - lo_ == min((hi_ - lo_)[:2]), 0.8, 0.2) * np.array([1, 1, 0]) - np.array([0, 0, 0.3]), hi_ + np.where(hi_ - lo_ == min((hi_ - lo_)[:2]), 0.8, 0.2) * np.array([1, 1, 0]) + np.array([0, 0, 0.3])) for k_, L in GL.items() if k_.startswith(room) for lo_, hi_ in L]
        if ops: cut = ADD(ops)
        r = assembly(a, 'Rooms', STRUCTB + UNITB + Bag(ROOMS), cut)
        if r is not None: ROOMS.append(r)
for a in ('LOBBY', 'LIBRARY'):
    r = assembly(a, 'Rooms', STRUCTB + UNITB + Bag(ROOMS))
    if r is not None: ROOMS.append(r)
ROOMB = Bag(ROOMS)
LJ = SUB(ADD([to_man(d) for d in LOBJ]), STRUCTB)
emit(LJ, None, '04b F1 LOBBY (designed glass + timber)::Timber Roof joists', '#C9B79F', 1, 'wood', 'Rooms', noview=True)
AUD['lobby'] = 'roof plate moved from +13.0-13.25 (4 in above the F2 platform) to an 8 in slab flush with the platform; joists dropped 1 ft between the beams'
# 4e platforms: each floor's decks rebuilt as one 8 in slab from its plan outline, notched round columns/cores, stopping at unit + room walls
DECKS = {}; DECKFILL = {}
for a in sorted(A):
    if not a.startswith('DECK::'): continue
    polys = []; z0 = min(d['lo'][2] for d in A[a]); z1 = max(d['hi'][2] for d in A[a])
    for d in A[a]:
        P = d['V'][d['F']]; nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); top = (nrm[:, 2] > 1e-9) & (np.abs(P[:, :, 2] - z1).max(1) < 0.01)
        polys += [Polygon(t[:, :2]).buffer(0) for t in P[top]]
    pl = unary_union([p for p in polys if p.area > 1e-8]).buffer(0.005, join_style=2).buffer(-0.005, join_style=2)
    raw_parts = len(A[a])
    bz = [d for d in beams if abs(d['hi'][2] - z0) < 0.02]
    slabs = [Polygon([(d['lo'][0], d['lo'][1]), (d['hi'][0], d['lo'][1]), (d['hi'][0], d['hi'][1]), (d['lo'][0], d['hi'][1])]) for u_ in A if u_.startswith('UNIT::') for d in A[u_] if d['color'].lower() == '#c8beaf' and abs(d['lo'][2] - z0) < 0.02]
    slabs += [Polygon([(d['lo'][0], d['lo'][1]), (d['hi'][0], d['lo'][1]), (d['hi'][0], d['hi'][1]), (d['lo'][0], d['hi'][1])]) for d in A.get('LOBBY', []) if 'Timber Roof slab' in d['layer'] and abs(d['lo'][2] - z0) < 0.02]
    FL2 = unary_union([pl] + slabs); fills = []
    for d in bz:
        b = Polygon([(d['lo'][0], d['lo'][1]), (d['hi'][0], d['lo'][1]), (d['hi'][0], d['hi'][1]), (d['lo'][0], d['hi'][1])]); ax_ = 0 if d['hi'][0] - d['lo'][0] > d['hi'][1] - d['lo'][1] else 1
        # v39: the deck may stop at the beam face or its centreline; slide the deck across the beam (perpendicular to its run only, so no tabs past the deck ends)
        sw = unary_union([shapely.affinity.translate(FL2, *((dx, 0) if ax_ == 1 else (0, dx))) for dx in (-1.05, -0.7, -0.35, 0.35, 0.7, 1.05)])
        f = b.difference(FL2).intersection(sw)
        for q in getattr(f, 'geoms', [f]):
            if q.geom_type == 'Polygon' and (q.bounds[2 + ax_] - q.bounds[ax_]) > 1.5 and q.area > 0.3: fills.append(q.buffer(0.01, join_style=2))
    if fills: pl = unary_union([pl] + fills).buffer(0.005, join_style=2).buffer(-0.005, join_style=2)
    DECKFILL[a] = round(sum(q.area for q in fills), 1)
    cs = []
    for p in getattr(pl, 'geoms', [pl]):
        cs.append(np.array(p.exterior.coords)[:-1][::(1 if p.exterior.is_ccw else -1)])
        for r in p.interiors: cs.append(np.array(r.coords)[:-1][::(-1 if r.is_ccw else 1)])
    M = m3.CrossSection(cs, m3.FillRule.Positive).extrude(z1 - z0).translate((0, 0, z0))
    before = M.volume()
    M = SUB(SUB(SUB(M, STRUCTB), UNITB), ROOMB)
    DECKS[a] = dict(parts=raw_parts, trimmed_cuft=round(before - M.volume(), 1), top=round(float(z1), 3))
    emit(M, None, A[a][0]['layer'], '#EEE8DF', 1, 'deck', 'Platforms', src=[d['id'] for d in A[a]])
AUD['platforms'] = DECKS; AUD['platform_area_added_over_beams_sqft'] = DECKFILL
UT = {}
for a, L in A.items():   # unit floors vs platform tops
    if a.startswith('UNIT::'):
        fl = [d for d in L if d['color'].lower() == '#c8beaf']
        if fl: UT[a[6:]] = round(float(max(d['hi'][2] for d in fl)), 3)
AUD['unit_floor_tops'] = collections.Counter(round(v % 12, 3) for v in UT.values())
AUD['unit_floor_tops'] = {f'{k} ft above level': v for k, v in AUD['unit_floor_tops'].items()}
# 4f roofs: PV racks merged into one frame per unit, panels kept, sitting on the cleaned unit roofs
G = collections.defaultdict(list)
for d in A['PV']:
    d['part'] = 'roof'; M = to_man(d)
    if M is None: emit_raw(d, 'Roofs')
    else: G[(d['col'], d['op'], d['kind'], d['layer'])].append(M)
for (c, op, k, l), L in G.items(): emit(SUB(ADD(L), UNITB), None, l, c, op, k, 'Roofs', 'roof')
# everything else unchanged (masonry, furniture, cafe planting)
for a in ('RUIN', 'FURN', 'MISC'):
    for d in A.get(a, []): emit_raw(d, {'RUIN': 'Masonry', 'FURN': 'Furniture', 'MISC': 'Rooms'}[a])

# ---------------------------------------------------------------- 5. audit (after): clashes left between the cleaned solids
# v42 (Cindi): handles on every door - lever + rose on both faces, 3'-6" above the door bottom, 3 in in from the latch edge
DOORS = []
for o in OUT:
    if o['kind'] == 'door':
        M = m3.Manifold(m3.Mesh(vert_properties=o['V'].astype(np.float32), tri_verts=o['F'].astype(np.uint32)))
        for q in M.decompose(): b = q.bounding_box(); DOORS.append((np.array(b[:3]), np.array(b[3:])))
for d in D:
    if d['layer'].startswith('08') and str(d['color']).lower() == '#c8a06e':
        lo, hi = d['V'].min(0), d['V'].max(0); sz = hi - lo
        if 6.5 < sz[2] < 7.6 and min(sz[0], sz[1]) < 0.4 and 2.4 < max(sz[0], sz[1]) < 3.6: DOORS.append((lo.astype(float), hi.astype(float)))
HND = []
for lo, hi in DOORS:
    sz = hi - lo
    if sz[2] < 6 or min(sz[0], sz[1]) > 0.5: continue
    wa = 0 if sz[0] > sz[1] else 1; ta = 1 - wa; width = sz[wa]
    for k in range(max(1, int(round(width / 3.3)))):   # double / wide doors: one handle per leaf
        e = lo[wa] + (k + 1) * width / max(1, int(round(width / 3.3))) - 0.25; zc = lo[2] + 3.5
        for side, t0 in ((-1, lo[ta]), (1, hi[ta])):
            r0 = np.zeros(3); r1 = np.zeros(3); r0[wa], r1[wa] = e - 0.08, e + 0.08; r0[ta], r1[ta] = sorted((t0, t0 + side * 0.05)); r0[2], r1[2] = zc - 0.12, zc + 0.12
            l0 = np.zeros(3); l1 = np.zeros(3); l0[wa], l1[wa] = e - 0.45, e + 0.03; l0[ta], l1[ta] = sorted((t0 + side * 0.13, t0 + side * 0.2)); l0[2], l1[2] = zc - 0.03, zc + 0.03
            s0 = np.zeros(3); s1 = np.zeros(3); s0[wa], s1[wa] = e - 0.03, e + 0.03; s0[ta], s1[ta] = sorted((t0, t0 + side * 0.2)); s0[2], s1[2] = zc - 0.03, zc + 0.03
            HND += [cube(r0, r1), cube(l0, l1), cube(s0, s1)]
if HND: emit(ADD(HND), None, '15 DOOR HANDLES (lever sets, v42)::lever handles', '#40464F', 1, 'handle', 'Furniture')
AUD['door_handles'] = f'{len(DOORS)} doors, {len(HND) // 3} lever sets (both faces)'
def V_(L): return sum(m.volume() for m in L)
after = dict(
    columns_x_beams=round(ISECT(BM, COLB), 4), beams_x_cores=round(ISECT(BM, COREB), 4),
    units_x_structure=round(sum(ISECT(u, COLB + Bag([BM]) + COREB) for u in UNITS), 4), rooms_x_structure=round(sum(ISECT(r, COLB + Bag([BM]) + COREB) for r in ROOMS), 4))
AUD['after'] = after
AUD['solids_out'] = sum(1 for o in OUT if o['solid']); AUD['raw_out'] = sum(1 for o in OUT if not o['solid'])
json.dump(AUD, open('audit_v2.json', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
pickle.dump(OUT, open('clean.pkl', 'wb'))
print(json.dumps({k: AUD[k] for k in ('duplicates', 'flush_seams', 'overlaps', 'timber', 'platforms', 'unit_floor_tops', 'after', 'solids_out', 'raw_out')}, indent=1, default=str))
