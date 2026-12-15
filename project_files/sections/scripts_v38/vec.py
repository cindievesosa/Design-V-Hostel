# v38 long section A as a layered vector PDF (Cindi, 7 Dec: "the output should not be a jpg but a 4k pdf that has all the linework
# details ... set up in code to be organized layers by hierarchy"). usage: vec.py cutsA_v4.json "Long Section" out_stem
# - beyond the cut: fills traced from exact facet-ID renders, true hidden-line edges (creases + outlines only), weights by depth
# - the cut: shapely poche from the cleaned solids (clean.py), plan style; ground strata, footings, elevators drawn as vectors
# - each drawing layer is its own PDF page, merged into one PDF with nested optional-content layers (Acrobat / Illustrator groups)
import sys, os, json, pickle, subprocess, urllib.parse, collections, numpy as np, cv2
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import PathPatch, Circle
from matplotlib.path import Path
from matplotlib.collections import LineCollection, PathCollection
from PIL import Image
from shapely.geometry import Polygon, MultiPolygon, box, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize, voronoi_diagram
from shapely import affinity
matplotlib.rcParams['pdf.fonttype'] = 42; matplotlib.rcParams['path.simplify'] = False
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf', '/root/.fonts/montserrat-latin-700-normal.ttf'): fm.fontManager.addfont(f)
CUTS_JSON, TITLE, STEM = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 5100, 3300; DPI = 300; Dd = 170.0; CU, CZ, SY = -1.5, 20.0, -570
K = '#1F2328'; LW = 1.3
os.makedirs('tmp38', exist_ok=True)
# ------------------------------------------------------------------ tiles (per-floor orthogonal cut polylines)
J = json.load(open(CUTS_JSON))['A']
BANDS = {'F1': (-30, 12), 'F2': (12, 24), 'F3': (24, 36), 'F4': (36, 48), 'F5': (48, 120)}
TILES = []
for fl, (z0, z1) in BANDS.items():
    segs = sorted([(ya, min(xa, xb) - 877, max(xa, xb) - 877) for (xa, ya), (xb, yb) in zip(J[fl][:-1], J[fl][1:]) if ya == yb], key=lambda s: s[1])
    for i, (c, u0, u1) in enumerate(segs): TILES.append((c, -200 if i == 0 else u0, 200 if i == len(segs) - 1 else u1, z0, z1))
CUTV = sorted(set(t[0] for t in TILES)); print('cuts', CUTV)
# ------------------------------------------------------------------ renders + matrices per cut
def cam_for(c): return dict(p=[CU, c + Dd, CZ], t=[CU, 0, CZ], fov=51, n=[0, -1, 0], c=c, sy=SY)
def ids(png):
    a = np.asarray(Image.open(png).convert('RGB')).astype(np.int64); return ((a[:, :, 0] << 16) | (a[:, :, 1] << 8) | a[:, :, 2]) - 1
R = {}
for c in CUTV:
    for ps in ('o', 'g'):
        out = f'tmp38/id_{c}_{ps}.png'
        if not os.path.exists(out):
            q = 'pass=' + ps + '&cam=' + urllib.parse.quote(json.dumps(cam_for(c)))
            subprocess.run(['node', 'shoot_id.js', q, out, str(W), str(H)], check=True, capture_output=True)
    M = json.load(open(f'tmp38/id_{c}_o.json')); PM = np.array(M['P']).reshape(4, 4).T @ np.array(M['V']).reshape(4, 4).T
    R[c] = dict(o=ids(f'tmp38/id_{c}_o.png'), g=ids(f'tmp38/id_{c}_g.png'), M=PM, cam=np.array(cam_for(c)['p'], float))
def proj(c, X):
    X = np.c_[X, np.ones(len(X))]; q = (R[c]['M'] @ X.T).T; w = q[:, 3]; return np.c_[(q[:, 0] / w + 1) / 2 * W, (1 - q[:, 1] / w) / 2 * H], w
# picture plane: every tile camera sits Dd in front of its own cut, so all cuts share one (u,z) -> px map (checked against the matrices)
kk = (H / 2) / np.tan(np.radians(51 / 2)) / Dd
c0 = CUTV[0]; t, _ = proj(c0, np.array([[CU + 10, c0, CZ], [CU, c0, CZ]])); SX = np.sign(t[0, 0] - t[1, 0])
def P(u, z): return W / 2 + SX * kk * (np.asarray(u, float) - CU), H / 2 - SY - kk * (np.asarray(z, float) - CZ)
chk, _ = proj(c0, np.array([[-81.5, c0, 0.0]])); assert abs(chk[0, 0] - P(-81.5, 0)[0]) < 0.5 and abs(chk[0, 1] - P(-81.5, 0)[1]) < 0.5, (chk, P(-81.5, 0))
print('screen x per +x model:', SX, '(-1 = looking south, west on the right)')
U_of_px = lambda x: (x - W / 2) / (SX * kk) + CU
def trect(u0, u1, z0, z1):
    xa, ya = P(u0, z1); xb, yb = P(u1, z0); x0, x1 = sorted((xa, xb))
    return max(0, int(round(x0))), min(W, int(round(x1))), max(0, int(round(ya))), min(H, int(round(yb)))
meta = pickle.load(open('sc38/meta.pkl', 'rb')); OBJ = meta['OBJ']; FO = meta['FO']; FN = meta['FN']
CLEAN = pickle.load(open('clean.pkl', 'rb'))
# ------------------------------------------------------------------ layers (one matplotlib figure each)
FIG = {}
def L(name):
    if name not in FIG:
        f = plt.figure(figsize=(17, 11), dpi=DPI); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, W); a.set_ylim(H, 0); a.axis('off'); f.patch.set_alpha(0); FIG[name] = (f, a)
    return FIG[name][1]
def ppath(g, xy=None):
    vs = []; cs = []
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.geom_type != 'Polygon': continue
        for r in [p.exterior, *p.interiors]:
            a = np.array(r.coords)
            if xy is None: x, y = P(a[:, 0], a[:, 1]); pts = np.c_[x, y]
            else: pts = a
            vs += list(pts); cs += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 2) + [Path.CLOSEPOLY]
    return Path(vs, cs) if vs else None
def patch(ax, g, xy=None, **kw):
    pth = ppath(g, xy)
    if pth is not None: ax.add_patch(PathPatch(pth, **kw))
def mix(c, t):   # colour c faded toward white by t
    c = np.array(matplotlib.colors.to_rgb(c)); return tuple(c + (1 - c) * np.clip(t, 0, 1))

# ------------------------------------------------------------------ 1. beyond: composite facet-ID images per tile
FID = np.full((H, W), -1, np.int64); GID = np.full((H, W), -1, np.int64); TC = np.full((H, W), np.nan)
for c, u0, u1, z0, z1 in TILES:
    x0, x1, y0, y1 = trect(u0, u1, z0, z1)
    if x1 > x0 and y1 > y0: FID[y0:y1, x0:x1] = R[c]['o'][y0:y1, x0:x1]; GID[y0:y1, x0:x1] = R[c]['g'][y0:y1, x0:x1]; TC[y0:y1, x0:x1] = c
GRPS = ['Masonry', 'Rooms', 'Cores', 'Structure/Foundations', 'Structure/Columns', 'Structure/Beams', 'Platforms', 'Units', 'Roofs', 'Furniture', 'Ground']
LAYER_OF = {'Masonry': 'Existing masonry', 'Rooms': 'Rooms F1-F2', 'Cores': 'Cores + elevators', 'Structure/Foundations': 'Timber structure/Columns',
            'Structure/Columns': 'Timber structure/Columns', 'Structure/Beams': 'Timber structure/Beams', 'Platforms': 'Platforms + floors', 'Units': 'Units',
            'Roofs': 'Roofs + PV', 'Furniture': 'Furniture', 'Ground': 'Ground plane beyond'}
# fills: one label per (layer, colour); traced to vector polygons (holes kept), drawn with a hairline of their own colour so no gaps show
lab = {}; LUT = np.zeros(len(FO) + 1, np.int64) - 1
for f_ in range(len(FO)):
    o = OBJ[FO[f_]]; key = (LAYER_OF[o['grp']], o['col'].upper(), o['kind'] if o['kind'] in ('beam', 'column') else '')
    if key not in lab: lab[key] = len(lab)
    LUT[f_] = lab[key]
LBL = np.where(FID >= 0, LUT[np.maximum(FID, 0)], -1)
def trace(mask, eps=0.6):
    cs, hier = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    vs = []; cc = []
    for i, ct in enumerate(cs):
        ct = cv2.approxPolyDP(ct, eps, True)[:, 0, :].astype(float)
        if len(ct) < 3: continue
        a = 0.5 * np.sum(ct[:, 0] * np.roll(ct[:, 1], -1) - np.roll(ct[:, 0], -1) * ct[:, 1]); hole = hier[0][i][3] >= 0
        if (a > 0) == hole: ct = ct[::-1]
        ct = ct + 0.5; vs += list(ct) + [ct[0]]; cc += [Path.MOVETO] + [Path.LINETO] * (len(ct) - 1) + [Path.CLOSEPOLY]
    return Path(vs, cc) if vs else None
MASK = {}
for (lay, col, kd), i in lab.items():
    m = LBL == i
    if not m.any(): continue
    pth = trace(m); MASK[(lay, col, kd)] = m
    if pth is not None: L(lay + '/Fill').add_patch(PathPatch(pth, fc=col, ec=col, lw=0.15, zorder=1))
# beam + column grain (speckle like the plan beams), vector dots
rng = np.random.default_rng(7)
for (lay, col, kd), m in MASK.items():
    if kd not in ('beam', 'column'): continue
    yy, xx = np.nonzero(m); n = int(len(xx) * 0.012)
    if n == 0: continue
    s = rng.choice(len(xx), n, replace=False); dk = '#9E8865' if kd == 'column' else '#B5A386'; lt = '#EFE8DC' if kd == 'column' else '#F3EEE6'
    cols = np.where(rng.random(n) < 0.6, dk, lt)
    L(lay + '/Grain').scatter(xx[s] + rng.random(n), yy[s] + rng.random(n), s=0.35, c=cols, lw=0, alpha=0.75)
# glass (see-through) over everything behind it
glab = collections.defaultdict(list)
for f_ in np.unique(GID[GID >= 0]):
    o = OBJ[FO[f_]]; glab[(LAYER_OF[o['grp']], o['col'].upper(), o['op'])].append(f_)
for (lay, col, op), fl in glab.items():
    pth = trace(np.isin(GID, fl))
    if pth is not None: L(lay + '/Glass').add_patch(PathPatch(pth, fc=col, ec='none', alpha=min(1, op * 1.6)))

# ------------------------------------------------------------------ 2. beyond: hidden-line edges
EA, EB, F1, F2 = meta['EA'].astype(float), meta['EB'].astype(float), meta['f1'], meta['f2']
EO = FO[F1]; EG = np.array([OBJ[o]['grp'] for o in EO]); EK = np.array([OBJ[o]['kind'] for o in EO]); EOP = np.array([OBJ[o]['op'] for o in EO])
STY = {   # layer: (colour, outline pt, crease pt)   - structure + platforms keep the soft wood tone (v29), masonry at half weight
    'Structure/Columns': ('#9C8B70', 0.55, 0.35), 'Structure/Beams': ('#9C8B70', 0.55, 0.35), 'Platforms': ('#A3967F', 0.5, 0.3),
    'Units': ('#6E767F', 0.5, 0.28), 'Roofs': ('#6E767F', 0.5, 0.28), 'Rooms': ('#6E767F', 0.45, 0.25), 'Cores': ('#6E767F', 0.5, 0.3),
    'Masonry': ('#9AA0A7', 0.2, 0.12), 'Furniture': ('#A9AEB5', 0.3, 0.2)}
def visible(A2, B2, fa, fb, IDI, step=1.0, nb=1):
    d = B2 - A2; Ln = np.hypot(d[:, 0], d[:, 1]); n = np.maximum(2, np.ceil(Ln / step).astype(int) + 1)
    off = np.r_[0, np.cumsum(n)[:-1]]; idx = np.repeat(np.arange(len(n)), n); t = (np.arange(n.sum()) - off[idx]) / (n[idx] - 1)
    pts = A2[idx] + d[idx] * t[:, None]; xi = np.clip(np.floor(pts[:, 0]).astype(int), 0, W - 1); yi = np.clip(np.floor(pts[:, 1]).astype(int), 0, H - 1)
    v = np.zeros(len(t), bool); a_ = fa[idx]; b_ = fb[idx]
    for dy in range(-nb, nb + 1):
        for dx in range(-nb, nb + 1):
            q = IDI[np.clip(yi + dy, 0, H - 1), np.clip(xi + dx, 0, W - 1)]; v |= (q == a_) | ((q == b_) & (b_ >= 0))
    # runs of visible samples per edge -> parameter intervals
    start = v & np.r_[True, ~v[:-1] | (idx[1:] != idx[:-1])]; end = v & np.r_[~v[1:] | (idx[1:] != idx[:-1]), True]
    si = np.nonzero(start)[0]; ei = np.nonzero(end)[0]
    return idx[si], t[si], t[ei]
SEG = collections.defaultdict(list)   # (layer, colour) -> list of (segments, lw)
for c in CUTV:
    tl = [tt for tt in TILES if tt[0] == c]; cam = R[c]['cam']
    A3, B3 = EA.copy(), EB.copy()
    ina, inb = A3[:, 1] <= c + 1e-4, B3[:, 1] <= c + 1e-4; keep = ina | inb
    onp = (np.abs(A3[:, 1] - c) < 0.02) & (np.abs(B3[:, 1] - c) < 0.02)
    keep &= ~onp & (EG != 'Ground') & (EG != 'Structure/Foundations')
    sel = np.nonzero(keep)[0]; A3, B3 = A3[sel], B3[sel]
    tt = np.clip((c - A3[:, 1]) / np.where(np.abs(B3[:, 1] - A3[:, 1]) < 1e-9, 1e-9, B3[:, 1] - A3[:, 1]), 0, 1)
    fa_ = A3[:, 1] > c; fb_ = B3[:, 1] > c
    A3[fa_] = A3[fa_] + (B3[fa_] - A3[fa_]) * tt[fa_, None]; B3[fb_] = A3[fb_] + (B3[fb_] - A3[fb_]) * tt[fb_, None]
    A2, wa = proj(c, A3); B2, wb = proj(c, B3)
    for _, u0, u1, z0, z1 in tl:   # clip to the tile rectangle (Liang-Barsky)
        x0, x1, y0, y1 = trect(u0, u1, z0, z1)
        d = B2 - A2; t0 = np.zeros(len(d)); t1 = np.ones(len(d)); ok = np.ones(len(d), bool)
        for p_, q_ in ((-d[:, 0], A2[:, 0] - x0), (d[:, 0], x1 - A2[:, 0]), (-d[:, 1], A2[:, 1] - y0), (d[:, 1], y1 - A2[:, 1])):
            with np.errstate(divide='ignore', invalid='ignore'):
                r = q_ / p_
            ok &= ~((p_ == 0) & (q_ < 0))
            t0 = np.where(p_ < 0, np.maximum(t0, r), t0); t1 = np.where(p_ > 0, np.minimum(t1, r), t1)
        ok &= t1 > t0 + 1e-9; ii = np.nonzero(ok)[0]
        if not len(ii): continue
        a2 = A2[ii] + d[ii] * t0[ii, None]; b2 = A2[ii] + d[ii] * t1[ii, None]
        e = sel[ii]; glass = EOP[e] < 1
        for gm, IDI in ((~glass, R[c]['o']), (glass, R[c]['g'])):
            jj = np.nonzero(gm)[0]
            if not len(jj): continue
            k_, ts, te = visible(a2[jj], b2[jj], F1[e[jj]], F2[e[jj]], IDI)
            P0 = a2[jj][k_] + (b2[jj][k_] - a2[jj][k_]) * ts[:, None]; P1 = a2[jj][k_] + (b2[jj][k_] - a2[jj][k_]) * te[:, None]
            okl = np.hypot(*(P1 - P0).T) > 1.2; k_, P0, P1 = k_[okl], P0[okl], P1[okl]
            ee = e[jj][k_]; mid = (A3[ii][jj][k_] + B3[ii][jj][k_]) / 2
            vv = cam[None, :] - mid; s1 = (FN[F1[ee]] * vv).sum(1) > 0; s2 = np.where(F2[ee] >= 0, (FN[np.maximum(F2[ee], 0)] * vv).sum(1) > 0, ~s1)
            sil = s1 != s2; depth = (wa[ii][jj][k_] + wb[ii][jj][k_]) / 2
            fac = np.clip(1.25 - (depth - Dd) / 110.0, 0.45, 1.0)
            for g in np.unique(EG[ee]):
                if g not in STY: continue
                m_ = EG[ee] == g; col, so, sc = STY[g]
                lw = np.where(sil[m_], so, sc) * fac[m_]
                SEG[(g, col)].append((np.stack([P0[m_], P1[m_]], 1), lw))
# corrugation ribs on the unit skins
RA, RB, RF = meta['RA'].astype(float), meta['RB'].astype(float), meta['RF']
for c in CUTV:
    keep = (RA[:, 1] <= c) & (RB[:, 1] <= c)
    if not keep.any(): continue
    A2, wa = proj(c, RA[keep]); B2, _ = proj(c, RB[keep]); ff = RF[keep]
    for _, u0, u1, z0, z1 in [tt for tt in TILES if tt[0] == c]:
        x0, x1, y0, y1 = trect(u0, u1, z0, z1)
        inn = (np.minimum(A2[:, 0], B2[:, 0]) >= x0) & (np.maximum(A2[:, 0], B2[:, 0]) <= x1)
        a2 = A2[inn].copy(); b2 = B2[inn].copy(); a2[:, 1] = np.clip(a2[:, 1], y0, y1); b2[:, 1] = np.clip(b2[:, 1], y0, y1)
        if not len(a2): continue
        k_, ts, te = visible(a2, b2, ff[inn], np.full(inn.sum(), -1), R[c]['o'], nb=0)
        P0 = a2[k_] + (b2[k_] - a2[k_]) * ts[:, None]; P1 = a2[k_] + (b2[k_] - a2[k_]) * te[:, None]
        okl = np.hypot(*(P1 - P0).T) > 2; SEG[('Units/Corrugation', '#8E989F')].append((np.stack([P0[okl], P1[okl]], 1), np.full(okl.sum(), 0.18)))
def draw_lines(ax, segs, col, alpha=1.0):
    S = np.concatenate([s for s, _ in segs]); Wt = np.concatenate([w for _, w in segs])
    for lo_, hi_ in ((0, 0.16), (0.16, 0.22), (0.22, 0.3), (0.3, 0.38), (0.38, 0.46), (0.46, 9)):
        m = (Wt >= lo_) & (Wt < hi_)
        if m.any(): ax.add_collection(LineCollection(S[m], colors=col, linewidths=float(np.median(Wt[m])), alpha=alpha, capstyle='round', joinstyle='round'))
for (g, col), segs in SEG.items():
    lay = 'Units/Corrugation' if g == 'Units/Corrugation' else LAYER_OF[g] + '/Lines'
    draw_lines(L(lay), segs, col)
print('beyond done', {k[0]: sum(len(s) for s, _ in v) for k, v in SEG.items()})

# ------------------------------------------------------------------ 3. the cut (poche) from the cleaned solids
def sl(V, F, c):
    Pp = V[F]; s = Pp[:, :, 1] - c; m = (s.min(1) < 0) & (s.max(1) > 0); segs = []
    for tri, ss in zip(Pp[m], s[m]):
        pts = []
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]; sa, sb = ss[i], ss[(i + 1) % 3]
            if (sa < 0) != (sb < 0) and sa != sb:
                t = sa / (sa - sb); q = a + (b - a) * t; pts.append((round(float(q[0]), 4), round(float(q[2]), 4)))
        if len(pts) == 2 and pts[0] != pts[1]: segs.append(LineString(pts))
    if not segs: return None
    polys = list(polygonize(unary_union(segs)))
    if not polys: return None
    g = Polygon()
    for p in polys: g = g.symmetric_difference(p)
    return g
CUT = collections.defaultdict(list)
for c in CUTV:
    pk = f'tmp38/cut_{c}.pkl'
    if os.path.exists(pk): S = pickle.load(open(pk, 'rb'))
    else:
        S = collections.defaultdict(list)
        for o in CLEAN:
            if o['layer'].startswith('14'): continue
            y = o['V'][:, 1]
            if not (y.min() < c < y.max()): continue
            g = sl(o['V'].astype(np.float64), o['F'], c)
            if g is None or g.is_empty: continue
            k = 'brick' if o['kind'] == 'ruin' else 'glass' if o['kind'] == 'glass' else 'pv' if o['kind'] == 'pv' else 'furn' if o['grp'] == 'Furniture' else 'cut'
            S[k].append((g, o['col'], o['layer']))
        S = dict(S); pickle.dump(S, open(pk, 'wb'))
    for _, u0, u1, z0, z1 in [tt for tt in TILES if tt[0] == c]:
        Rb = box(u0, z0, u1, z1)
        for k, Lk in S.items():
            for g, col, l in Lk:
                h = g.buffer(0).intersection(Rb)
                if not h.is_empty: CUT[k].append((h, col, l))
REMOVE = [(box(-71.0, 35.9, -58.5, 36.75), '07'), (box(-82.1, 22.9, -80.9, 24.1), '02')]   # v24/v32 Cindi: F4 west bridge run along the cut; floating beam at grid 1 F3
for k in list(CUT):
    o_ = []
    for g, c_, l in CUT[k]:
        for rb, lp in REMOVE:
            if l.startswith(lp): g = g.buffer(0).difference(rb)
        if l.startswith('03') and 'shaft' in l.lower(): g = g.buffer(0).intersection(box(-500, -50, 500, 59.26))
        if -0.6 < g.bounds[1] < -0.05: g = affinity.translate(g, 0, -g.bounds[1])   # v28: slabs just below grade sit on the ground line
        if not g.is_empty: o_.append((g, c_, l))
    CUT[k] = o_
def hollow(g, l):
    g = g.buffer(0); b = g.bounds; w = b[2] - b[0]; h = b[3] - b[1]
    if min(w, h) > 2.0 and g.area > 0.7 * w * h: return g.difference(g.buffer(-(0.17 if 'polycarbonate' in l else 0.4)))
    return g
brick = unary_union([g for g, c_, l in CUT.get('brick', [])]).buffer(0)
_others = [g.buffer(0) for g, c_, l in CUT.get('cut', []) if not l.startswith('07')] + [g.buffer(0) for g, c_, l in CUT.get('brick', [])]
_dk = []
for g, c_, l in CUT.get('cut', []):   # v4: deck strips run on to the next cut element within 1.5 ft
    if not l.startswith('07'): continue
    for p in getattr(g.buffer(0), 'geoms', [g.buffer(0)]):
        a0, z0, a1, z1 = p.bounds; ext = [p]; band = box(-500, z0 + 0.05, 500, z1 - 0.05)
        hits = [h for h in (o.intersection(band) for o in _others) if not h.is_empty]
        Rr = [h.bounds[0] for h in hits if h.bounds[0] >= a1 - 0.05 and h.bounds[0] - a1 < 1.5]; Lf = [h.bounds[2] for h in hits if h.bounds[2] <= a0 + 0.05 and a0 - h.bounds[2] < 1.5]
        if Rr: ext.append(box(a1 - 0.01, z0, min(Rr) + 0.01, z1))
        if Lf: ext.append(box(max(Lf) - 0.01, z0, a0 + 0.01, z1))
        _dk.append(unary_union(ext))
cut = unary_union([hollow(g, l) for g, c_, l in CUT.get('cut', []) if not l[:2] in ('07', '02')])
deckc = unary_union(_dk).difference(cut)
structc = unary_union([g.buffer(0) for g, c_, l in CUT.get('cut', []) if l.startswith('02')]).difference(cut).buffer(0.02).buffer(-0.02)
ax = L('Section cut/Furniture')
for g, c_, l in CUT.get('furn', []): patch(ax, g.buffer(0), fc='white', ec='#A9AEB5', lw=0.4)
ax = L('Section cut/Glass + PV')
for g, c_, l in CUT.get('glass', []):
    g = g.buffer(0); patch(ax, g, fc='#EEF3F7', ec='none')
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        a0, z0, a1, z1 = p.bounds; vert = (z1 - z0) > (a1 - a0)
        for t in (0.2, 0.5, 0.8):
            ln = (LineString([(a0 + t * (a1 - a0), z0 - 1), (a0 + t * (a1 - a0), z1 + 1)]) if vert else LineString([(a0 - 1, z0 + t * (z1 - z0)), (a1 + 1, z0 + t * (z1 - z0))])).intersection(p)
            for q in getattr(ln, 'geoms', [ln]):
                if q.geom_type == 'LineString' and not q.is_empty: x, y = P(*np.array(q.coords).T); ax.plot(x, y, color='#8E9DA7', lw=0.35)
        patch(ax, p, fc='none', ec=K, lw=0.5)
for g, c_, l in CUT.get('pv', []): patch(ax, g.buffer(0), fc='white', ec=K, lw=0.5)
# all cut walls / decks / units / cores: white fill + ONE 1.3 pt outline, touching pieces merged (plan style)
ALLC = unary_union([cut.buffer(0.03, join_style=2), deckc.buffer(0.03, join_style=2)]).buffer(-0.03, join_style=2)
ax = L('Section cut/Walls, floors + units'); patch(ax, ALLC, fc='white', ec='none'); patch(ax, ALLC, fc='none', ec=K, lw=LW, joinstyle='miter')
for p in getattr(deckc, 'geoms', [deckc]):   # 3 thin CLT lamella lines in each cut deck
    if p.is_empty: continue
    a0, z0, a1, z1 = p.bounds
    for t in (1 / 3, 2 / 3):
        ln = LineString([(a0 - 1, z0 + t * (z1 - z0)), (a1 + 1, z0 + t * (z1 - z0))]).intersection(p.buffer(-0.02))
        for q in getattr(ln, 'geoms', [ln]):
            if q.geom_type == 'LineString' and not q.is_empty: x, y = P(*np.array(q.coords).T); ax.plot(x, y, color='#C9B79F', lw=0.35)
ax = L('Section cut/Beams + columns')   # v34: every cut beam/column = its own white box with a full border
for p in getattr(structc, 'geoms', [structc]):
    if not p.is_empty: patch(ax, p, fc='white', ec='none'); patch(ax, p, fc='none', ec=K, lw=LW, joinstyle='miter')
ax = L('Section cut/Existing masonry')   # Cindi 7 Dec: masonry strokes at 50%
patch(ax, brick, fc='white', ec='none')
if not brick.is_empty:
    b0, z0, b1, z1 = brick.bounds
    hat = unary_union([LineString([(c0, z0 - 1), (c0 + (z1 - z0) + 2, z1 + 1)]) for c0 in np.arange(b0 - (z1 - z0) - 1, b1 + 1, 0.75)]).intersection(brick)
    segs = [np.c_[P(*np.array(q.coords).T)] for q in getattr(hat, 'geoms', [hat]) if q.geom_type == 'LineString' and not q.is_empty]
    ax.add_collection(LineCollection(segs, colors='#40464F', linewidths=0.16))
    patch(ax, brick, fc='none', ec=K, lw=LW * 0.5, joinstyle='miter')
print('cut done')

# ------------------------------------------------------------------ 4. elevators (Cindi: an actual elevator, wires above + below, aligned with the platforms)
E = json.load(open('elevators.json')); SILL = E['sills']; ZT = E['top']; PIT = E['pit']
ecut = {c for c in CUTV if 40 < c < 42}
ax = L('Elevators/Equipment'); axr = L('Elevators/Ropes + cables')
def R_(u0, z0, u1, z1, **kw): patch(ax, box(min(u0, u1), min(z0, z1), max(u0, u1), max(z0, z1)), **kw)
def LN(a, us, zs, **kw): x, y = P(np.asarray(us, float), np.asarray(zs, float)); a.plot(x, y, **kw)
for s in E['shafts']:
    yc = (s['y0'] + s['y1']) / 2; cut_here = [c for c in ecut if s['y0'] < c < s['y1']]
    if not cut_here: continue
    west = s['west']; i0, i1 = s['x0'] + 0.5, s['x1'] - 0.5        # inside faces of the shaft
    land = i0 if west else i1; far = i1 if west else i0; dirn = 1 if west else -1
    carW = min(5.2, (i1 - i0) - 1.9); cwW = 0.75
    c0 = land + dirn * 0.12; c1 = c0 + dirn * carW; ucc = (c0 + c1) / 2           # car (landing side) + counterweight (far side)
    w0 = far - dirn * 0.35; w1 = w0 - dirn * cwW; ucw = (w0 + w1) / 2
    zc = SILL[3] if west else SILL[1]; zw = PIT + 1.2 + (SILL[-1] - zc)             # car parked at F4 (west) / F2 (east); weight mirrors it
    for zs in SILL:   # landing doors in every opening, sill flush with the platform top
        R_(land - dirn * 0.02, zs, land + dirn * 0.22, zs + 7.0, fc='white', ec=K, lw=0.45); LN(ax, [land + dirn * 0.1] * 2, [zs, zs + 7.0], color=K, lw=0.25)
        R_(land - dirn * 0.25, zs - 0.12, land + dirn * 0.3, zs, fc='white', ec=K, lw=0.45)
    # car: platform, cab, door, sling (stiles, crosshead, plank), guide shoes
    R_(c0, zc - 0.33, c1, zc, fc='white', ec=K, lw=0.6)
    R_(c0, zc, c1, zc + 8.0, fc='none', ec=K, lw=0.6)
    R_(c0 + dirn * 0.05, zc + 0.05, c0 + dirn * 0.2, zc + 7.0, fc='#C2D1DC', ec=K, lw=0.4)
    LN(ax, [c0 + dirn * 0.2, c1], [zc + 7.0, zc + 7.0], color=K, lw=0.3)
    R_(c0 - dirn * 0.0, zc + 8.0, c1, zc + 8.15, fc='white', ec=K, lw=0.4)
    for us in (c0 + dirn * 0.35, c1 - dirn * 0.35): LN(ax, [us, us], [zc - 0.9, zc + 9.0], color=K, lw=0.5)
    R_(c0 + dirn * 0.2, zc + 8.75, c1 - dirn * 0.2, zc + 9.1, fc='white', ec=K, lw=0.5)
    R_(c0 + dirn * 0.2, zc - 0.9, c1 - dirn * 0.2, zc - 0.55, fc='white', ec=K, lw=0.5)
    # guide rails (car on its sling line, weight on its own pair), full height pit -> top
    for ur in (c0 + dirn * 0.35 - dirn * 0.12, c1 - dirn * 0.35 + dirn * 0.12, w0 + dirn * 0.08, w1 - dirn * 0.08): LN(ax, [ur, ur], [PIT, ZT - 1.2], color='#6E767F', lw=0.3)
    # counterweight: frame + stacked filler weights
    R_(w0, zw, w1, zw + 7.0, fc='white', ec=K, lw=0.6)
    for zf in np.arange(zw + 0.5, zw + 7.0, 0.5): LN(ax, [w0, w1], [zf, zf], color=K, lw=0.25)
    # machine at the top (traction sheave + motor on a bedplate) - the wires above
    zb = ZT - 0.5 - 2.3; r = 0.85; r2 = 0.5; zs_ = zb + 0.35 + 0.55 + r; zd = zs_ + r - r2
    U_ = lambda sv: ucc + dirn * np.asarray(sv, float); sd = dirn * (ucw - ucc) - r2
    R_(i0, zb, i1, zb + 0.35, fc='white', ec=K, lw=0.6)                                   # bedplate across the shaft
    R_(U_(r - 0.6), zb + 0.35, U_(r + 1.0), zs_ - 0.15, fc='white', ec=K, lw=0.6)         # traction motor under the sheave
    for (sc, zc_, rc) in ((r, zs_, r), (sd, zd, r2)):
        x_, y_ = P(U_(sc), zc_); ax.add_patch(Circle((x_, y_), rc * kk, fc='white', ec=K, lw=0.6)); ax.add_patch(Circle((x_, y_), 0.12 * kk, fc='white', ec=K, lw=0.4))
    th1 = np.linspace(np.pi, np.pi / 2, 12); th2 = np.linspace(np.pi / 2, 0, 12)
    for dz in (-0.06, 0.06):   # hoist ropes: car crosshead -> over the traction sheave -> over the deflector -> counterweight
        sv = np.r_[dz, dz, r + (r + dz) * np.cos(th1), sd + (r2 - dz) * np.cos(th2), sd + r2 - dz, sd + r2 - dz]
        zv = np.r_[zc + 9.1, zs_, zs_ + (r + dz) * np.sin(th1), zd + (r2 - dz) * np.sin(th2), zd, zw + 7.0]
        LN(axr, U_(sv), zv, color=K, lw=0.35)
    # wires below: compensation chain car -> pit loop -> weight, travelling cable car -> loop -> shaft wall at mid height
    tt = np.linspace(0, np.pi, 30); zl = PIT + 1.0
    hw = abs(ucw - ucc) / 2; zl = PIT + 1.0 + hw
    LN(axr, np.r_[ucc, (ucc + ucw) / 2 - (ucw - ucc) / 2 * np.cos(tt), ucw], np.r_[zc - 0.9, zl - hw * np.sin(tt), zw], color='#40464F', lw=0.35, ls=(0, (3, 1.5)))
    zwall = 30.0; ut = c1 - dirn * 0.6; uw = far - dirn * 0.05; zlo = min(zc - 0.9, zwall) - abs(zc - 0.9 - zwall) / 2 - 1.0; rr = abs(uw - ut) / 2
    LN(axr, np.r_[ut, ut, (ut + uw) / 2 - (uw - ut) / 2 * np.cos(tt), uw, uw], np.r_[zc - 0.9, zlo + rr, zlo + rr - rr * np.sin(tt), zlo + rr, zwall], color='#40464F', lw=0.35)
    R_(far - dirn * 0.0, zwall - 0.3, far - dirn * 0.35, zwall + 0.3, fc='white', ec=K, lw=0.4)
    # pit: spring buffers under car and weight
    for ub, wb in ((ucc, 0.9), (ucw, 0.6)):
        R_(ub - wb / 2, PIT, ub + wb / 2, PIT + 0.25, fc='white', ec=K, lw=0.45)
        zz = np.linspace(PIT + 0.25, PIT + 1.6, 9); LN(ax, ub + np.where(np.arange(9) % 2, wb * 0.3, -wb * 0.3), zz, color=K, lw=0.4)
        R_(ub - wb / 2, PIT + 1.6, ub + wb / 2, PIT + 1.75, fc='white', ec=K, lw=0.45)
print('elevators done')

# ------------------------------------------------------------------ 5. ground: footings in gravel, soil, soil + gravel mix, bedrock (clean hatch, fading down the page)
ZPAGE = CZ - (H - H / 2 + SY) / kk
U0, U1 = sorted((U_of_px(-20), U_of_px(W + 20)))
Z_SOIL, Z_MIX = -6.0, -14.0
pits = [box(s['x0'] + 0.5, -5.0, s['x1'] - 0.5, 0) for s in E['shafts'] if any(s['y0'] < c < s['y1'] for c in ecut)]
pitc = unary_union([g for g, c_, l in CUT.get('cut', []) if l.startswith('03') and g.bounds[1] < -1])
NOGO = unary_union([brick, pitc] + pits).buffer(0)
# footings: under every ground-floor timber column seen beyond, at its position in the drawing (pier + spread footing in a gravel bed)
FOOT = []
for c, u0, u1, z0, z1 in TILES:
    if z0 > 0: continue
    for o in CLEAN:
        if o['layer'].startswith('14') and 'piers' in o['layer']:
            V = o['V']; cx, cy = V[:, 0].mean(), V[:, 1].mean()
            if cy > c: continue
            zz = np.linspace(0.3, 8.0, 12); p2, _ = proj(c, np.c_[np.full(12, cx), np.full(12, cy + 0.5), zz]); x = p2[0, 0]
            u = U_of_px(x)
            if not (min(u0, u1) <= u <= max(u0, u1)): continue
            hit = False
            for (px_, py_) in p2:
                xi, yi = int(px_), int(py_)
                if 0 <= xi < W and 0 <= yi < H:
                    f_ = R[c]['o'][yi, xi]
                    if f_ >= 0 and OBJ[FO[f_]]['grp'] == 'Structure/Columns': hit = True; break
            if hit: FOOT.append((u, cy))
FOOT.sort(key=lambda t: -t[1]); fu = []
for u, cy in FOOT:
    if all(abs(u - v) > 4.0 for v in fu) and not NOGO.buffer(0.5).intersects(box(u - 2.6, -6, u + 2.6, 0)): fu.append(u)
print('footings at u', [round(u, 1) for u in sorted(fu)])
ftg = unary_union([box(u - 0.875, -3.5, u + 0.875, 0) for u in fu] + [box(u - 2.25, -5.0, u + 2.25, -3.5) for u in fu])
grav = unary_union([Polygon([(u - 3.0, -5.75), (u + 3.0, -5.75), (u + 3.9, 0), (u - 3.9, 0)]) for u in fu]).difference(ftg)
NOGO2 = unary_union([NOGO, ftg, grav])
fade = lambda z: np.clip((-np.asarray(z) / (-ZPAGE)) ** 1.1 * 0.88, 0, 0.9)
gr_all = box(U0, ZPAGE - 4, U1, 0).difference(NOGO)
patch(L('Ground/Fill'), gr_all, fc='white', ec='none')
def poisson(region, r, seed, tries=20):
    parts = [p for p in getattr(region, 'geoms', [region]) if p.geom_type == 'Polygon' and p.area > r * r]
    out = [poisson1(p, r, seed + i, tries) for i, p in enumerate(parts)]
    out = [o for o in out if len(o)]
    return np.concatenate(out) if out else np.zeros((0, 2))
def poisson1(region, r, seed, tries=20):   # even, clean stone spacing (Bridson)
    b = region.bounds; rg = np.random.default_rng(seed); cs = r / np.sqrt(2); gw = int((b[2] - b[0]) / cs) + 1; gh = int((b[3] - b[1]) / cs) + 1
    grid = -np.ones((gh, gw), int); pts = []; act = []
    from shapely.prepared import prep
    pr = prep(region)
    def put(p):
        pts.append(p); act.append(len(pts) - 1); grid[int((p[1] - b[1]) / cs), int((p[0] - b[0]) / cs)] = len(pts) - 1
    for _ in range(200):
        p = (rg.uniform(b[0], b[2]), rg.uniform(b[1], b[3]))
        if pr.contains(Point(p)): put(p); break
    while act:
        i = act[rg.integers(len(act))]; ok = False
        for _ in range(tries):
            a = rg.uniform(0, 2 * np.pi); d = rg.uniform(r, 2 * r); p = (pts[i][0] + d * np.cos(a), pts[i][1] + d * np.sin(a))
            if not (b[0] <= p[0] < b[2] and b[1] <= p[1] < b[3]): continue
            gx, gy = int((p[0] - b[0]) / cs), int((p[1] - b[1]) / cs)
            nb = grid[max(0, gy - 2):gy + 3, max(0, gx - 2):gx + 3]; nb = nb[nb >= 0]
            if any((pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2 < r * r for j in nb): continue
            if not pr.contains(Point(p)): continue
            put(p); ok = True; break
        if not ok: act.remove(i)
        if len(pts) > 60000: break
    return np.array(pts)
def pebbles(ax, pts, rmin, rmax, seed, lw=0.3, base='#5F666E'):
    rg = np.random.default_rng(seed); paths = []; cols = []
    for (u, z) in pts:
        rr = rg.uniform(rmin, rmax); asp = rg.uniform(0.6, 0.9); n = 7; ang = np.sort(rg.uniform(0, 2 * np.pi, n)); rad = rr * rg.uniform(0.82, 1.0, n)
        th = rg.uniform(0, np.pi); xs = rad * np.cos(ang); ys = rad * np.sin(ang) * asp; xx = u + xs * np.cos(th) - ys * np.sin(th); zz = z + xs * np.sin(th) + ys * np.cos(th)
        x, y = P(xx, zz); v = np.c_[x, y]; paths.append(Path(np.r_[v, v[:1]], [Path.MOVETO] + [Path.LINETO] * (n - 1) + [Path.CLOSEPOLY])); cols.append(mix(base, fade(z)))
    ax.add_collection(PathCollection(paths, facecolors='white', edgecolors=cols, linewidths=lw))
def earth(ax, region, cell, seed, density=1.0, base='#5F666E', lw=0.3, feather=None, avoid=None, clear=0.0):
    # classic EARTH hatch: 3 short parallel strokes per cell, alternating 45 / -45 deg in a checkerboard
    from shapely.prepared import prep
    pr = prep(region); b = region.bounds; rg = np.random.default_rng(seed); segs = []; cols = []
    for i, u in enumerate(np.arange(b[0], b[2], cell)):
        for j, z in enumerate(np.arange(b[3], b[1], -cell)):
            cu_, cz_ = u + cell / 2, z - cell / 2
            if rg.random() > density: continue
            if feather and cz_ < feather[0] and rg.random() > np.clip((cz_ - feather[1]) / (feather[0] - feather[1]), 0, 1): continue
            if not pr.contains(Point(cu_, cz_)): continue
            if avoid is not None and avoid.query((cu_, cz_))[0] < clear: continue
            sgn = 1 if (i + j) % 2 else -1; L_ = cell * 0.62; d = np.array([1, sgn]) / np.sqrt(2); nrm = np.array([-d[1], d[0]])
            for k in (-1, 0, 1):
                c_ = np.array([cu_, cz_]) + nrm * k * cell * 0.17; a = c_ - d * L_ / 2; e = c_ + d * L_ / 2
                xa, ya = P(a[0], a[1]); xb, yb = P(e[0], e[1]); segs.append([(xa, ya), (xb, yb)]); cols.append(mix(base, fade(cz_)))
    ax.add_collection(LineCollection(segs, colors=cols, linewidths=lw, capstyle='round'))
wav = lambda z0, amp, seed: (lambda rg: Polygon([(u, z0 + amp * np.sin(u / 7.3 + rg.uniform(0, 6)) + amp * 0.5 * np.sin(u / 2.9)) for u in np.linspace(U0, U1, 400)] + [(U1, z0 - 60), (U0, z0 - 60)]))(np.random.default_rng(seed))
soil = box(U0, Z_SOIL - 3, U1, 0).difference(wav(Z_SOIL, 0.45, 1)).difference(NOGO2)
mixr = box(U0, Z_MIX - 4, U1, Z_SOIL + 2).intersection(wav(Z_SOIL, 0.45, 1)).difference(wav(Z_MIX, 0.6, 2)).difference(NOGO2)
earth(L('Ground/Soil'), soil, 1.1, 11, 0.96, base='#6E767F', lw=0.28)
from scipy.spatial import cKDTree
mp = poisson(mixr.buffer(-0.35), 1.25, 5)
earth(L('Ground/Soil + gravel'), mixr, 1.25, 12, 0.6, base='#6E767F', lw=0.28, avoid=cKDTree(mp), clear=0.95)
pebbles(L('Ground/Soil + gravel'), mp, 0.16, 0.4, 6, lw=0.3)
pebbles(L('Ground/Gravel around footings'), poisson(grav.buffer(-0.1), 0.42, 7), 0.09, 0.17, 8, lw=0.28)
# bedrock: the packed stones Cindi liked (v26-v30), now from the mix layer down, never clipped flat, fading down the page
rgb = np.random.default_rng(3); n = int(900 * (Z_MIX - ZPAGE + 8) / 17)
cells = voronoi_diagram(MultiPoint(list(zip(rgb.uniform(U0 - 3, U1 + 3, n), rgb.uniform(ZPAGE - 6, Z_MIX + 2, n)))), envelope=box(U0 - 6, ZPAGE - 10, U1 + 6, Z_MIX + 8))
rock = wav(Z_MIX, 0.6, 2); paths = []; cols = []
for cell in cells.geoms:
    cc = cell.centroid
    if cc.y > Z_MIX - 0.5 + rgb.normal(0, 1.2) or cc.y < ZPAGE - 6 or not (U0 - 3 < cc.x < U1 + 3): continue
    dd = np.clip((Z_MIX - 1 - cc.y) / 9.0, 0, 1)
    if rgb.random() > 0.3 + 0.7 * dd: continue
    st = cell.buffer(-(0.42 + 0.55 * (1 - dd) * rgb.random()), join_style=1).buffer(0.28, join_style=1).difference(NOGO)
    if st.is_empty or st.area < 0.15 or not rock.buffer(0.4).contains(st.centroid): continue
    for p in getattr(st, 'geoms', [st]):
        if p.geom_type != 'Polygon': continue
        a = np.array(p.simplify(0.03).exterior.coords); x, y = P(a[:, 0], a[:, 1]); paths.append(Path(np.c_[x, y], [Path.MOVETO] + [Path.LINETO] * (len(a) - 2) + [Path.CLOSEPOLY])); cols.append(mix('#8B9097', fade(cc.y) * 0.95))
L('Ground/Bedrock').add_collection(PathCollection(paths, facecolors='white', edgecolors=cols, linewidths=0.45))
ax = L('Ground/Foundations')
patch(ax, ftg, fc='white', ec='none'); patch(ax, ftg, fc='none', ec=K, lw=1.0, joinstyle='miter')
rgf = np.random.default_rng(21)   # concrete: sparse stipple + small aggregate triangles
for p in getattr(ftg, 'geoms', [ftg]):
    pts = poisson(p.buffer(-0.15), 0.55, int(rgf.integers(1e6)))
    if len(pts):
        x, y = P(pts[:, 0], pts[:, 1]); ax.scatter(x, y, s=0.5, c='#5F666E', lw=0)
        for (u, z) in pts[::3]:
            a = rgf.uniform(0, 2 * np.pi); tri = np.array([[np.cos(a + k * 2.1), np.sin(a + k * 2.1)] for k in range(3)]) * 0.09 + [u, z]
            x, y = P(tri[:, 0], tri[:, 1]); ax.add_patch(matplotlib.patches.Polygon(np.c_[x, y], closed=True, fc='none', ec='#5F666E', lw=0.25))
x, y = P([U0, U1], [0, 0]); L('Ground/Ground line').plot(x, y, color=K, lw=4.4, solid_capstyle='butt')
print('ground done')

# ------------------------------------------------------------------ 6. grid + title
GX = [795.5, 825.5, 845.5, 865.5, 885.5, 905.5, 925.5, 955.5]
ax = L('Grid')
for i, g in enumerate(GX):
    u = g - 877; x, y = P([u, u], [-2, 70]); ax.plot(x, y, color='#B8BCC1', lw=0.36, dashes=(14, 3, 2, 3))
    bx, by = P(u, 74); ax.add_patch(Circle((bx, by), 1.6 * kk, fc='white', ec='#B8BCC1', lw=0.36))
    ax.text(bx, by, str(i + 1), ha='center', va='center', fontsize=8.7, family='Montserrat Medium', color='#8B9097')
FIG.setdefault('Title', None); f = plt.figure(figsize=(17, 11), dpi=DPI); f.patch.set_alpha(0); f.text(0.045, 0.925, TITLE, fontsize=32, family='Montserrat Medium', color=K, va='center'); FIG['Title'] = (f, None)

# ------------------------------------------------------------------ 7. one PDF page per layer -> merged PDF with nested layers
ORDER = [  # bottom -> top drawing order
    'Ground plane beyond/Fill', 'Existing masonry/Fill', 'Rooms F1-F2/Fill', 'Cores + elevators/Fill', 'Timber structure/Columns/Fill', 'Timber structure/Beams/Fill',
    'Platforms + floors/Fill', 'Units/Fill', 'Roofs + PV/Fill', 'Furniture/Fill',
    'Timber structure/Columns/Grain', 'Timber structure/Beams/Grain', 'Units/Corrugation',
    'Rooms F1-F2/Glass', 'Units/Glass', 'Cores + elevators/Glass', 'Roofs + PV/Glass', 'Furniture/Glass', 'Platforms + floors/Glass',
    'Existing masonry/Lines', 'Furniture/Lines', 'Rooms F1-F2/Lines', 'Cores + elevators/Lines', 'Platforms + floors/Lines', 'Units/Lines', 'Roofs + PV/Lines',
    'Timber structure/Beams/Lines', 'Timber structure/Columns/Lines', 'Grid',
    'Ground/Fill', 'Ground/Bedrock', 'Ground/Soil + gravel', 'Ground/Soil', 'Ground/Gravel around footings', 'Ground/Foundations',
    'Section cut/Furniture', 'Section cut/Glass + PV', 'Section cut/Walls, floors + units', 'Section cut/Beams + columns', 'Section cut/Existing masonry',
    'Elevators/Ropes + cables', 'Elevators/Equipment', 'Ground/Ground line', 'Title']
missing = [k for k in FIG if k not in ORDER]; assert not missing, missing
pages = []
for nm in ORDER:
    if nm not in FIG: continue
    fn = f'tmp38/L_{len(pages):02d}.pdf'; FIG[nm][0].savefig(fn, transparent=True); plt.close(FIG[nm][0]); pages.append((nm, fn))
import pikepdf
pdf = pikepdf.new(); pg = pdf.add_blank_page(page_size=(17 * 72, 11 * 72))
pg.Resources = pikepdf.Dictionary(XObject=pikepdf.Dictionary(), Properties=pikepdf.Dictionary())
pg.Resources.XObject = pikepdf.Dictionary(); pg.Resources.Properties = pikepdf.Dictionary()
OCG = {}
def ocg(name):
    if name not in OCG: OCG[name] = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.OCG, Name=pikepdf.String(name.split('/')[-1])))
    return OCG[name]
content = b'1 1 1 rg 0 0 1224 792 re f\n'
for i, (nm, fn) in enumerate(pages):
    src = pikepdf.open(fn); fx = pdf.copy_foreign(src.pages[0].as_form_xobject())
    parts = nm.split('/'); chain = ['/'.join(parts[:j + 1]) for j in range(len(parts))]
    for cn in chain: ocg(cn)
    md = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.OCMD, OCGs=pikepdf.Array([OCG[cn] for cn in chain]), P=pikepdf.Name.AllOn))
    pg.Resources.XObject[f'/X{i}'] = fx; pg.Resources.Properties[f'/M{i}'] = md
    content += f'/OC /M{i} BDC q /X{i} Do Q EMC\n'.encode()
pg.Contents = pdf.make_stream(content)
TOP = ['Title', 'Grid', 'Section cut', 'Elevators', 'Ground', 'Timber structure', 'Platforms + floors', 'Units', 'Roofs + PV', 'Rooms F1-F2', 'Cores + elevators', 'Existing masonry', 'Furniture', 'Ground plane beyond']
def order(prefix):
    kids = sorted({k[len(prefix) + 1:].split('/')[0] for k in OCG if k.startswith(prefix + '/')}, key=lambda s: [p[0] for p in pages].index(next(p[0] for p in pages if p[0].startswith(prefix + '/' + s))))
    out = []
    for kd in kids[::-1]:
        out.append(OCG[prefix + '/' + kd]); sub = order(prefix + '/' + kd)
        if len(sub): out.append(sub)
    return pikepdf.Array(out)
ORD = pikepdf.Array()
for t in TOP:
    if t not in OCG: continue
    ORD.append(OCG[t]); sub = order(t)
    if len(sub): ORD.append(sub)
pdf.Root.OCProperties = pikepdf.Dictionary(OCGs=pikepdf.Array(list(OCG.values())), D=pikepdf.Dictionary(Name=pikepdf.String('Long Section A'), Order=ORD, ON=pikepdf.Array(list(OCG.values())), BaseState=pikepdf.Name.ON))
pdf.Root.PageMode = pikepdf.Name.UseOC
pdf.docinfo['/Title'] = TITLE + ' A'
pdf.save(STEM + '.pdf', compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('saved', STEM + '.pdf', round(os.path.getsize(STEM + '.pdf') / 1e6, 1), 'MB,', len(pages), 'layers')
