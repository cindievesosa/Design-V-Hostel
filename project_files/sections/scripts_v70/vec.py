# v38 long section A as a layered vector PDF (Cindi, 7 Dec: "the output should not be a jpg but a 4k pdf that has all the linework
# details ... set up in code to be organized layers by hierarchy"). usage: vec.py cutsA_v4.json "Long Section" out_stem
# - beyond the cut: fills traced from exact facet-ID renders, true hidden-line edges (creases + outlines only), weights by depth
# - the cut: shapely poche from the cleaned solids (clean.py), plan style; ground strata, footings, elevators drawn as vectors
# - each drawing layer is its own PDF page, merged into one PDF with nested optional-content layers (Acrobat / Illustrator groups)
import sys, os, json, pickle, subprocess, urllib.parse, collections, numpy as np, cv2
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import PathPatch, Circle, Rectangle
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
IVORY = {'#E3D9C8': '#F0EEE9', '#C9B79F': '#E5E2DA', '#C8BEAF': '#E8E6DF', '#DDD1BF': '#ECE9E3'}   # v67 (Cindi 09:32): F1 + F2 beige more muted (saturation x0.6) + a bit lighter (22% to white); v42 was {'#E3D9C8': '#EFEADF', '#C9B79F': '#E2DBCB', '#C8BEAF': '#E6E0D2', '#DDD1BF': '#EAE4D7'}
K = '#000000'; LG = '#B4B9BF'; TSIL = '#8E949B'; LW = 0.65   # v39b (Cindi): poche linework black, everything behind it light grey   # v39 (Cindi): poche line 50% thinner (was 1.3 pt)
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
CLEAN = [o for o in pickle.load(open('clean.pkl', 'rb')) if not o.get('noview')]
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
    o = OBJ[FO[f_]]
    col_ = '#FFFFFF' if o['layer'].startswith('03') and o['kind'] in ('core', 'stair') else o['col'].upper()   # v39 (Cindi): cores white, no grey shade
    if o['layer'][:2] in ('04', '05', '06', '10', '11') and col_ in IVORY: col_ = IVORY[col_]   # v42 (Cindi): F1 + F2 wood shades -> muted ivory
    key = (LAYER_OF[o['grp']], col_, o['kind'] if o['kind'] in ('beam', 'column') else '')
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
    if pth is not None and lay == 'Existing masonry': col = matplotlib.colors.to_hex(mix(col, 0.5))   # v60 (Cindi): existing wall grey 50% lighter (a lighter grey, not opacity)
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
# v41 (Cindi): stone grain on the masonry fills - cool grey aggregate of mixed sizes + small flecks, unlike the warm fine timber speckle
for (lay, col, kd), m in MASK.items():
    if lay != 'Existing masonry': continue
    yy, xx = np.nonzero(m); n = int(len(xx) * 0.006)
    if n == 0: continue
    s = rng.choice(len(xx), n, replace=False); sz = rng.choice([0.25, 0.5, 0.9, 1.6], n, p=[0.45, 0.3, 0.17, 0.08])
    cols = rng.choice([matplotlib.colors.to_hex(mix(c_, 0.5)) for c_ in ('#8E949B', '#A7ADB3', '#C3C8CD')] + ['#FFFFFF'], n, p=[0.3, 0.35, 0.2, 0.15])   # v60: grain 50% lighter with the fill
    L('Existing masonry/Grain').scatter(xx[s] + rng.random(n), yy[s] + rng.random(n), s=sz, c=cols, lw=0, alpha=0.8, marker='o')
    k = n // 6; s2 = rng.choice(len(xx), k, replace=False); ang = rng.uniform(0, np.pi, k); ln = rng.uniform(1.5, 3.5, k)
    segs = np.stack([np.c_[xx[s2], yy[s2]], np.c_[xx[s2] + ln * np.cos(ang), yy[s2] + ln * np.sin(ang)]], 1)
    L('Existing masonry/Grain').add_collection(LineCollection(segs, colors=matplotlib.colors.to_hex(mix('#9AA0A7', 0.5)), linewidths=0.35, alpha=0.7, capstyle='round'))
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
    draw_lines(L(lay), segs, LG)
print('beyond done', {k[0]: sum(len(s) for s, _ in v) for k, v in SEG.items()})
# ------------------------------------------------------------------ 2b. CAD plants (v39 Cindi: "replace the plants on the right in the garden with cad plants")
# the cafe planting is left out of the renders (prep.py); each plant becomes a 2D CAD symbol at its true spot + depth, clipped by whatever stands in front of it
FD = meta['FD']; PLC = LG
def scene_y(xs, ys):   # y (depth) of the visible surface at pixels; -inf = nothing there
    f = FID[ys, xs]; c = TC[ys, xs]; ok = (f >= 0) & np.isfinite(c); f = np.maximum(f, 0); c = np.where(np.isfinite(c), c, 0)
    u = U_of_px(xs + 0.5); z = CZ + (H / 2 - SY - (ys + 0.5)) / kk
    Cc = np.c_[np.full(len(u), CU), c + Dd, np.full(len(u), CZ)]; d = np.c_[u, c, z] - Cc
    N = FN[f]; den = np.einsum('ij,ij->i', N, d); den = np.where(np.abs(den) < 1e-9, 1e-9, den)
    t = (FD[f] - np.einsum('ij,ij->i', N, Cc)) / den
    return np.where(ok, Cc[:, 1] + t * d[:, 1], -np.inf)
def blob(cx, cy, rx, ry, n, rng, amp=0.09):   # scalloped CAD shrub outline
    th = np.linspace(0, 2 * np.pi, 360, endpoint=False); k = rng.uniform(0.9, 1.06, n); ph = rng.uniform(0, 2 * np.pi)
    seg = ((th + ph) % (2 * np.pi)) / (2 * np.pi) * n; i = np.floor(seg).astype(int) % n; fr = seg - np.floor(seg)
    r = k[i] * (1 - amp + amp * 2 * np.sqrt(np.clip(np.sin(np.pi * fr), 0, 1)))
    return np.c_[cx + rx * r * np.cos(th), cy + ry * r * np.sin(th)]
def plant_artists(kind, bx, by, w, h, rng, lw):
    A_ = []   # (vertices, closed, fill)
    if kind == 'shrub':
        o_ = blob(bx, by - h * 0.5, w / 2, h / 2, rng.integers(9, 14), rng); A_.append((o_, True, True))
        for _ in range(rng.integers(3, 6)):   # leaf clusters inside
            cx = bx + rng.uniform(-0.28, 0.28) * w; cy = by - h * rng.uniform(0.45, 0.85); a0 = rng.uniform(0.9, 2.2) * np.pi / 2
            th = np.linspace(a0, a0 + rng.uniform(1.6, 2.4), 12); rr = rng.uniform(0.08, 0.13) * w
            A_.append((np.c_[cx + rr * np.cos(th), cy - rr * np.abs(np.sin(th))], False, False))
        for s_ in (-1, 0, 1):   # branches from the base
            tx = bx + s_ * w * rng.uniform(0.12, 0.2); ty = by - h * rng.uniform(0.3, 0.42)
            A_.append((np.array([[bx, by], [(bx + tx) / 2 + s_ * w * 0.02, (by + ty) / 2], [tx, ty]]), False, False))
    elif kind == 'grass':
        nb = rng.integers(13, 20); tips = []; blades = []
        for j in range(nb):
            a = np.radians(rng.uniform(-62, 62)); L_ = h * rng.uniform(0.65, 1.0) * (1 - 0.25 * abs(a) / np.radians(62)); x0 = bx + rng.uniform(-0.12, 0.12) * w
            t_ = np.linspace(0, 1, 10); bend = 0.35 * np.sign(a) * t_ ** 2
            xs = x0 + np.sin(a) * L_ * t_ * 0.55 * w / h + bend * w * 0.18; ys = by - np.cos(a) * L_ * t_ + 0.25 * L_ * t_ ** 3 * abs(np.sin(a))
            blades.append(np.c_[xs, ys]); tips.append(blades[-1])
        allp = np.vstack(tips)
        try:
            hull = MultiPoint([tuple(p) for p in allp]).convex_hull.buffer(0)
            A_.append((np.array(hull.exterior.coords), True, 'fillonly'))
        except Exception: pass
        A_ += [(b_, False, False) for b_ in blades]
    else:   # perennial: stems with pointed leaflets
        ns = rng.integers(3, 6)
        for j in range(ns):
            a = np.radians(rng.uniform(-35, 35)); L_ = h * rng.uniform(0.7, 1.0); t_ = np.linspace(0, 1, 12)
            xs = bx + np.sin(a) * L_ * t_ * 0.6 * w / h + 0.15 * np.sign(a) * w * t_ ** 2; ys = by - np.cos(a) * L_ * t_
            A_.append((np.c_[xs, ys], False, False))
            for q in np.linspace(0.3, 0.95, rng.integers(3, 5)):
                k = int(q * 11); px_, py_ = xs[k], ys[k]
                for sd in (-1, 1):
                    ang = a + sd * np.radians(rng.uniform(40, 65)); ll = w * rng.uniform(0.1, 0.16) * (1.1 - q * 0.4)
                    ex, ey = px_ + np.sin(ang) * ll, py_ - np.cos(ang) * ll; mx, my = (px_ + ex) / 2, (py_ + ey) / 2; nx, ny = -(ey - py_) * 0.28, (ex - px_) * 0.28
                    A_.append((np.array([[px_, py_], [mx + nx, my + ny], [ex, ey], [mx - nx, my - ny]]), True, True))
    return A_
axp = L('Landscape/CAD plants'); prng = np.random.default_rng(39); nplant = 0
PL = [o for o in CLEAN if o['kind'] == 'plant']
for o in sorted(PL, key=lambda o: o['V'][:, 1].mean()):   # far to near
    lo, hi = o['V'].min(0).astype(float), o['V'].max(0).astype(float); x0, y0 = (lo[:2] + hi[:2]) / 2; r = (hi[0] - lo[0]) / 2; zb = lo[2]
    tl = [t for t in TILES if t[1] <= x0 <= t[2] and t[3] <= zb < t[4] and y0 < t[0]]
    if not tl: continue
    c = tl[0][0]; (bx, by), _ = proj(c, np.array([[x0, y0, zb]]))[0][0], None
    s = kk * Dd / ((c + Dd) - y0); w = 2 * r * 1.05 * s; h = max(1.7, (hi[2] - zb) * 1.3) * s
    kind = prng.choice(['shrub', 'grass', 'perennial'], p=[0.45, 0.3, 0.25]); arts = plant_artists(kind, bx, by, w, h, prng, 0.4)
    allv = np.vstack([a_[0] for a_ in arts]); X0, Y0 = np.floor(allv.min(0)).astype(int) - 2; X1, Y1 = np.ceil(allv.max(0)).astype(int) + 2
    X0, Y0 = max(X0, 0), max(Y0, 0); X1, Y1 = min(X1, W - 1), min(Y1, H - 1)
    yy, xx = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; sy_ = scene_y(xx.ravel(), yy.ravel()).reshape(xx.shape)
    vis = (sy_ <= y0 + 0.3 * r) & (np.nan_to_num(TC[Y0:Y1 + 1, X0:X1 + 1], nan=-1e9) > y0)
    if not vis.any(): continue
    m = np.zeros((H, W), bool); m[Y0:Y1 + 1, X0:X1 + 1] = vis; cp = trace(m, eps=0.4)
    if cp is None: continue
    clip = PathPatch(cp, transform=axp.transData, fc='none', ec='none'); axp.add_patch(clip); clip.set_visible(False)
    lw = float(np.clip(0.42 * s / kk, 0.2, 0.45))
    for vtx, closed, fill in arts:
        if closed:
            pth = Path(np.r_[vtx, vtx[:1]], [Path.MOVETO] + [Path.LINETO] * (len(vtx) - 1) + [Path.CLOSEPOLY])
            pp = PathPatch(pth, fc='white' if fill else 'none', ec='none' if fill == 'fillonly' else PLC, lw=lw, joinstyle='round'); axp.add_patch(pp); pp.set_clip_path(clip)
        else:
            ln, = axp.plot(vtx[:, 0], vtx[:, 1], color=PLC, lw=lw, solid_capstyle='round'); ln.set_clip_path(clip)
    nplant += 1
print('CAD plants', nplant, 'of', len(PL))
# ------------------------------------------------------------------ 2c. trees (v41 Cindi: her 1/8" elevation trees at the model's tree spots, flat to the section, depth-correct)
TREES = pickle.load(open('trees/trees_v1.pkl', 'rb'))
OKT = [k for k in ('Large deciduous 18 m', 'Pine 15 m', 'Birch 14 m') if k in TREES]   # v42 (Cindi): the taller trees with long trunks (full-skirt forest pine left out)
TPOS = []
for d in pickle.load(open('v9.pkl', 'rb')):
    if not d['layer'].startswith('09'): continue
    V = d['V'].astype(float); lowv = V[V[:, 2] < 1.0]; base = (lowv if len(lowv) else V)[:, :2].mean(0)
    TPOS.append((float(base[0]), float(base[1]), float(V[:, 2].max()), float(max(np.ptp(V[:, 0]), np.ptp(V[:, 1]))), d['layer'].split('::')[1]))
def tpath(sub, f, bx, by):
    vs = []; cs = []
    for s_ in sub:
        for seg in s_:
            if seg[0] == 'M': vs.append(seg[1]); cs.append(Path.MOVETO)
            elif seg[0] == 'L': vs.append(seg[1]); cs.append(Path.LINETO)
            elif seg[0] == 'C': vs += list(seg[1:]); cs += [Path.CURVE4] * 3
            elif seg[0] == 'Z' and vs: vs.append(vs[-1]); cs.append(Path.CLOSEPOLY)
    if not vs: return None
    a = np.array(vs, float); return Path(np.c_[bx + a[:, 0] * f, by - a[:, 1] * f], cs)
# v43 (Cindi): no trees inside the cores, lifts, stair glass or cut units/rooms, nor in the areas she circled
NOTREE = np.zeros((H, W), bool)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for o in CLEAN:
    lay = o['layer'][:2]
    if lay not in ('03', '13', '08', '04', '05') or o['layer'].startswith('04b'): continue
    V = o['V'].astype(float); ylo, yhi = V[:, 1].min(), V[:, 1].max()
    for c, u0, u1, z0, z1 in TILES:
        if ylo >= c or V[:, 0].max() < u0 or V[:, 0].min() > u1 or V[:, 2].max() < z0 or V[:, 2].min() > z1: continue
        if lay not in ('03', '13') and yhi <= c: continue   # units/rooms only where the cut opens them up
        Vc = V.copy(); Vc[:, 1] = np.minimum(Vc[:, 1], c - 0.01); pxy, w = proj(c, Vc)
        if (w <= 0).any(): continue
        if 'cc' not in o:   # one hull per connected piece (merged layers hold many separate boxes)
            Fo = o['F']; g_ = coo_matrix((np.ones(len(Fo) * 3), (np.r_[Fo[:, 0], Fo[:, 1], Fo[:, 2]], np.r_[Fo[:, 1], Fo[:, 2], Fo[:, 0]])), shape=(len(V), len(V)))
            o['cc'] = connected_components(g_, directed=False)[1]
        hm_ = np.zeros((H, W), np.uint8)
        for k_ in np.unique(o['cc']):
            q_ = pxy[o['cc'] == k_]
            if len(q_) >= 3: cv2.fillConvexPoly(hm_, cv2.convexHull(np.round(q_).astype(np.int32)), 1)
        x0_, x1_, y0_, y1_ = trect(u0, u1, z0, z1); tm_ = np.zeros((H, W), bool); tm_[y0_:y1_, x0_:x1_] = True
        NOTREE |= hm_.astype(bool) & tm_
NOZONE = np.zeros((H, W), bool)
for (ua, ub, za, zb) in [(49.0, 72.0, 30.0, 120.0), (-31.6, -24.0, 25.0, 40.0)]:   # her red loops: west wing F4-F5, beside the east core at F3
    x0_, x1_, y0_, y1_ = trect(ua, ub, za, zb); NOZONE[y0_:y1_, x0_:x1_] = True
TGROW = {940.6: 1.5, 888.3: 1.3}   # 940.6 = the west-wing ground tree in her blue loop (kept clear of the red zone rule so it can grow), 888.3 = centre tree   # v43 (Cindi): centre tree + the west-wing ground tree she circled in blue, taller
axt = L('Landscape/Trees'); used = collections.Counter(); ntree = 0; TLOG = []; ROOTS = []
TYMAP = np.full((H, W), -np.inf, np.float32)   # depth of the nearest tree silhouette per pixel (people behind a tree are hidden)
TPOS.append((-17.0, 36.5, 70.0, 15.8, 'Cindi sketch v44'))   # v44 (Cindi): Pine 15 m just east of grid 4 where she sketched it, mirrored + bigger
for x0, y0, hm, wm, grp in sorted(TPOS, key=lambda t: t[1]):   # far to near
    tl = [t for t in TILES if t[1] <= x0 <= t[2] and t[3] <= 0.5 < t[4] and y0 < t[0]]
    if not tl: continue
    c = tl[0][0]; nm = min(OKT, key=lambda k: abs(np.log(TREES[k]['h'] / hm)) + 0.6 * abs(np.log(TREES[k]['w'] / max(wm, 5))) + 0.25 * used[k]); used[nm] += 1
    hm = hm * TGROW.get(round(x0 + 877, 1), 1.0)   # same species, just taller
    tflip = grp == 'Cindi sketch v44'
    if tflip: used[nm] -= 1; nm = 'Pine 15 m'; used[nm] += 1
    T_ = TREES[nm]; (bx, by) = proj(c, np.array([[x0, y0, 0.0]]))[0][0]; s = kk * Dd / ((c + Dd) - y0); f = s * hm / T_['h']
    X0 = int(max(0, bx + min(T_['x0'], -T_['x1']) * f - 3)); X1 = int(min(W - 1, bx + max(T_['x1'], -T_['x0']) * f + 3)); Y0 = int(max(0, by - hm * s - 3)); Y1 = int(min(H - 1, by + 3))
    if X1 <= X0 or Y1 <= Y0: continue
    yy, xx = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; sy_ = scene_y(xx.ravel(), yy.ravel()).reshape(xx.shape)
    vis = (sy_ <= y0 + 0.5) & (np.nan_to_num(TC[Y0:Y1 + 1, X0:X1 + 1], nan=-1e9) > y0) & ~NOTREE[Y0:Y1 + 1, X0:X1 + 1] & (~NOZONE[Y0:Y1 + 1, X0:X1 + 1] if round(x0 + 877, 1) != 940.6 else True)
    if not vis.any(): continue
    m = np.zeros((H, W), bool); m[Y0:Y1 + 1, X0:X1 + 1] = vis; cp = trace(m, eps=0.5)
    if cp is None: continue
    clip = PathPatch(cp, transform=axt.transData, fc='none', ec='none'); axt.add_patch(clip); clip.set_visible(False)
    for it in T_['items']:
        pth = tpath([[(sg[0],) + tuple((-p[0], p[1]) for p in sg[1:]) for sg in s_] for s_ in it['sub']] if tflip else it['sub'], f, bx, by)
        if pth is None: continue
        lw = max(it['lw'] * f * 72 / DPI, 0.25); sil = it['fill'] is not None   # v42 (Cindi): solid white trees, silhouette 50% heavier than the light grey inside
        pp = PathPatch(pth, fc='white' if sil else 'none', ec=TSIL if sil else (LG if it['stroke'] is not None else 'none'), lw=lw * (1.5 if sil else 1.0), joinstyle='round', capstyle='round')
        axt.add_patch(pp); pp.set_clip_path(clip)
        if sil:
            tm = np.zeros((H, W), np.uint8)
            for poly in pth.to_polygons(closed_only=False):
                if len(poly) > 2: cv2.fillPoly(tm, [np.round(poly).astype(np.int32)], 1)
            tm = tm.astype(bool) & m; TYMAP[tm] = np.maximum(TYMAP[tm], y0)
    bxi, byi = int(bx) - X0, int(by) - Y0; bw_ = max(2, int(0.8 * s)); win = vis[max(0, byi - int(5 * s)):max(1, byi), max(0, bxi - bw_):bxi + bw_ + 1]
    if win.size and win.mean() > 0.25: ROOTS.append(dict(x0=x0, y0=y0, c=c, bx=bx, f=f, s=s, hm=hm, nm=nm, flip=tflip))   # roots only where the tree's trunk is seen
    ntree += 1; TLOG.append((grp, round(x0 + 877, 1), round(y0, 1), round(hm), nm, int(bx), int(by - hm * s)))
print('trees', ntree, 'of', len(TPOS)); [print('  ', t) for t in TLOG]
# ------------------------------------------------------------------ 2d. people (v42 Cindi: her 1/8" people "throughout the scene tastefully")
# spots: points on visible floors/platforms just behind the cut, standing room clear (nothing in front, no wall through the body)
PEOP = pickle.load(open('trees/people_v1.pkl', 'rb'))
STAND = ['a boy standing looking in the camera', 'city girl with sunglasses talking on the phone', 'girl with water bottle looking at the ground',
         'asian woman standing with her arms folded', 'guy with a hoodie standing up', 'man in suit with his hands in his pockets standing looking good',
         'man with beanie standing looking down in the ground dwg models', 'old man with cap and glasses standing looking cute', 'woman standing seeing her from behind',
         'woman standing with a cup in her hands hero supporter k', 'woman with beanie and bag is standing looking straight at you', 'woman with beret standing looking from the side',
         'man talking in phone hero supporter p', 'woman taking selfie hero supporter f', 'a guy looking in trough a window', 'a photographer is hunkering down to get a steady photo',
         'man standing posing', 'old woman with a cane looking to the side']
WALK = ['bearded man walking', 'handsome walking man from the side', 'man from the back walking away', 'man from the side with beanie walking', 'person walking away from the camera',
        'woman walking away', 'woman walking slowly casually dressed', 'woman walking', 'the man in an old couple', 'the woman in an old couple', 'man dragging a bag']
GROUNDF = ['couple walking with their dog', 'woman with kid and stroller', 'kids running holding hands and playing', 'woman with sunglasses walking her dog', 'old men walking',
           'woman out walking and petting her dog']
for k in STAND + WALK + GROUNDF: assert k in PEOP, k
def zhit(xs, ys):   # z of the visible surface + whether it faces up
    f = FID[ys, xs]; c = TC[ys, xs]; ok = (f >= 0) & np.isfinite(c); f = np.maximum(f, 0); c = np.where(np.isfinite(c), c, 0)
    u = U_of_px(xs + 0.5); z = CZ + (H / 2 - SY - (ys + 0.5)) / kk
    Cc = np.c_[np.full(len(u), CU), c + Dd, np.full(len(u), CZ)]; d = np.c_[u, c, z] - Cc; N = FN[f]
    den = np.einsum('ij,ij->i', N, d); den = np.where(np.abs(den) < 1e-9, 1e-9, den); t = (FD[f] - np.einsum('ij,ij->i', N, Cc)) / den
    return np.where(ok, Cc[:, 2] + t * d[:, 2], np.nan), ok & (N[:, 2] > 0.9), np.where(ok, Cc[:, 1] + t * d[:, 1], -np.inf)
def draw_fig(ax, T_, bx, by, f, y0, flip, fill='white', alpha=1.0):
    X0 = int(max(0, bx + min(T_['x0'], -T_['x1']) * f - 3)); X1 = int(min(W - 1, bx + max(T_['x1'], -T_['x0']) * f + 3)); Y0 = int(max(0, by - T_['h'] * f - 3)); Y1 = int(min(H - 1, by + 2))
    yy, xx = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; sy_ = scene_y(xx.ravel(), yy.ravel()).reshape(xx.shape)
    vis = (sy_ <= y0 + 0.4) & (np.nan_to_num(TC[Y0:Y1 + 1, X0:X1 + 1], nan=-1e9) > y0) & ~(TYMAP[Y0:Y1 + 1, X0:X1 + 1] > y0)
    if vis.mean() < 0.45: return False
    m = np.zeros((H, W), bool); m[Y0:Y1 + 1, X0:X1 + 1] = vis; cp = trace(m, eps=0.4)
    if cp is None: return False
    clip = PathPatch(cp, transform=ax.transData, fc='none', ec='none'); ax.add_patch(clip); clip.set_visible(False)
    for it in T_['items']:
        sub = [[(sg[0],) + tuple((-p[0], p[1]) for p in sg[1:]) for sg in s_] for s_ in it['sub']] if flip else it['sub']
        pth = tpath(sub, f, bx, by)
        if pth is None: continue
        pp = PathPatch(pth, fc=fill if it['fill'] is not None and min(it['fill']) > 0.9 else 'none', alpha=alpha if it['fill'] is not None else 1.0,
                       ec=LG if it['stroke'] is not None else 'none', lw=max(it['lw'] * f * 72 / DPI, 0.3), joinstyle='round', capstyle='round')
        ax.add_patch(pp); pp.set_clip_path(clip)
    return True
axq = L('Landscape/People'); prr = np.random.default_rng(42); LEVELS = [0.0, 12.667, 24.667, 36.667, 48.667]
from shapely.prepared import prep as _prep
DECKTOP = {}
for o in CLEAN:   # platform tops (to stand on where the eye, at +20 ft, can't see the floor)
    if not o['layer'].startswith('07'): continue
    Pp = o['V'][o['F']].astype(float); nz = np.cross(Pp[:, 1] - Pp[:, 0], Pp[:, 2] - Pp[:, 0])[:, 2]; zt = Pp[:, :, 2].max()
    top = (nz > 1e-9) & (np.abs(Pp[:, :, 2] - zt).max(1) < 0.01)
    DECKTOP[round(float(zt), 3)] = _prep(unary_union([Polygon(t[:, :2]).buffer(0) for t in Pp[top]]).buffer(-0.7))
def spot(zl, c, u, y0):   # a standing spot: on a visible floor/platform, clear in front, no wall through the body
    if -48.6 < u < -31.6 or 28.6 < u < 49.0: return None
    (bx, by) = proj(c, np.array([[u, y0, zl]]))[0][0]; bx_, by_ = int(bx), int(by) - 1
    if not (0 <= bx_ < W and 0 <= by_ < H) or TC[by_, bx_] != c: return None
    if zl > 18:
        dk = DECKTOP.get(round(zl, 3))
        if dk is None or not dk.contains(Point(u, y0)): return None
    else:
        zh, up, yh = zhit(np.array([bx_]), np.array([by_]))
        if not (up[0] and abs(zh[0] - zl) < 0.25 and abs(yh[0] - y0) < 0.8): return None
    s = kk * Dd / ((c + Dd) - y0); hpx = 5.8 * s
    ys = np.linspace(by - 2, by - hpx, 12).astype(int); xs = np.full(12, bx_); xs2 = np.r_[xs - int(0.6 * s), xs + int(0.6 * s)]; ys2 = np.r_[ys, ys]
    _, _, yb = zhit(xs2, ys2)
    if np.mean(yb <= y0 + 0.3) < (0.95 if zl < 18 else 0.6) or np.mean(yb < y0 - 0.5) < 0.9: return None
    return (zl, c, u, y0, bx, by, s)
CAND = []
for c, u0, u1, z0, z1 in TILES:
    for zl in LEVELS:
        if not (z0 <= zl + 0.5 < z1) or zl + 6.2 > z1 + 0.01 and zl > 0: continue
        for u in np.arange(max(u0, -86) + 1.0, min(u1, 83) - 1.0, 1.25):
            if -48.6 < u < -31.6 or 28.6 < u < 49.0: continue   # not inside the stair cores / lifts
            for dd in (2.0, 3.5, 5.0, 7.0, 9.0, 12.0):
                q_ = spot(zl, c, u, c - dd)
                if q_: CAND.append(q_)
print('people spots', len(CAND), collections.Counter(t[0] for t in CAND))
PICK = []; quota = {0.0: 10, 12.667: 6, 24.667: 5, 36.667: 5, 48.667: 4}
for zl in LEVELS:
    cs = [t for t in CAND if t[0] == zl]; prr.shuffle(cs); n = 0
    for t in cs:
        if n >= quota[zl]: break
        if any(abs(t[4] - p[4]) < 5.5 * t[6] and abs(t[5] - p[5]) < 3 * t[6] for p in PICK): continue
        PICK.append(t); n += 1
# v44 (Cindi): a few couples/friends together, the kids + the mum with the stroller on the ground floor, people sitting on chairs + beds
PAIRS = [('the man in an old couple', 'the woman in an old couple'), ('sharp looking dude standing posing hero supporter c is his friend', 'man standing touching his cufflinks hero supporter c'),
         ('woman standing with a cup in her hands hero supporter k', 'woman with beret standing looking from the side')]
PAIRED = {n for p in PAIRS for n in p}
pool_s = [k for k in STAND if k not in PAIRED]; pool_w = [k for k in WALK if k not in PAIRED]
pool_g = [k for k in GROUNDF if k not in ('woman with kid and stroller', 'kids running holding hands and playing')]
prr.shuffle(pool_s); prr.shuffle(pool_w); prr.shuffle(pool_g); npeople = 0
DRAW = []   # (y0, bx, by, s, name, flip)
def _treehide(t):   # share of a 4 ft x 4 ft box at the spot that sits behind a nearer tree
    zl, c, u, y0, bx, by, s = t; a_ = TYMAP[int(max(0, by - 4 * s)):int(by), int(max(0, bx - 2 * s)):int(bx + 2 * s)]; return float(np.mean(a_ > y0)) if a_.size else 1.0
gp = [t for t in PICK if t[0] == 0.0]; prr.shuffle(gp); gp.sort(key=_treehide); fixed = {}   # kids + stroller where no tree hides them
for t, nm in zip(gp, ('woman with kid and stroller', 'kids running holding hands and playing')): fixed[id(t)] = nm
npair = 0; partner = {}
for t in sorted(PICK, key=lambda t: (t[0], -t[3])):
    if npair >= len(PAIRS) or id(t) in fixed or t[0] > 30: continue
    zl, c, u, y0, bx, by, s = t
    opts = [q for q in (spot(zl, c, u + du, y0 + dy) for du in (2.3, -2.3, 2.7, -2.7) for dy in (0.0, -0.5, 0.5)) if q
            and not any(p is not t and abs(q[4] - p[4]) < 4.5 * q[6] and abs(q[5] - p[5]) < 3 * q[6] for p in PICK + list(partner.values()))]
    if not opts: continue
    q = opts[0]; partner[id(t)] = q; a_, b_ = PAIRS[npair]; npair += 1
    left, right = (t, q) if t[4] < q[4] else (q, t)   # face each other
    DRAW.append((left[3], left[4], left[5], left[6], a_, False)); DRAW.append((right[3], right[4], right[5], right[6], b_, True))
for t in PICK:
    zl, c, u, y0, bx, by, s = t
    if id(t) in partner: continue
    r_ = prr.random()
    nm = fixed.get(id(t)) or (pool_g.pop() if zl == 0.0 and pool_g and r_ < 0.3 else pool_w.pop() if pool_w and r_ < 0.7 else pool_s.pop() if pool_s else pool_w.pop() if pool_w else None)
    if nm is None: continue
    DRAW.append((y0, bx, by, s, nm, bool(prr.random() < 0.5)))
# v55 (Cindi): her wheelchair user (original drawing, figs/wheelchair_fig.py) on the ground floor, in the lobby where she reads clearly
PEOP.update(pickle.load(open('trees/wheelchair_v1.pkl', 'rb'))); WCN = 'woman in wheelchair waving (v55, original)'
_wc = [q for q in CAND if q[0] == 0.0]; print('wheelchair candidates', len(_wc))
for q in sorted(_wc, key=lambda q: (round(_treehide(q), 1), abs(q[2] + 5), -q[3])):
    zl, c, u, y0, bx, by, s = q
    if any(abs(bx - d[1]) < 4.0 * s and abs(by - d[2]) < 3 * s for d in DRAW): continue
    DRAW.append((y0, bx, by, s, WCN, False)); print('wheelchair user at plan x', round(u + 877, 1), 'y', round(y0, 1)); break
# seats: furniture pieces in the cut units/rooms whose top sits 1'-4" to 2'-3" above their floor (beds, benches, chairs)
SITTERS = ['bald man sitting reading', 'guy sitting casually', 'happy woman sitting clapping her hands', 'man sitting looking at the side as a',
           'woman sitting and facing the camera', 'young man sitting chilling and looking at the side as a cad block']
prr.shuffle(SITTERS); SEATC = []
for o in CLEAN:
    if not (o['layer'][:2] in ('08', '10') and o['kind'] in ('furn', 'furnwood')): continue
    V = o['V'].astype(float); Fo = o['F']
    cc_ = connected_components(coo_matrix((np.ones(len(Fo) * 3), (np.r_[Fo[:, 0], Fo[:, 1], Fo[:, 2]], np.r_[Fo[:, 1], Fo[:, 2], Fo[:, 0]])), shape=(len(V), len(V))), directed=False)[1]
    for k_ in np.unique(cc_):
        Q = V[cc_ == k_]; lo, hi = Q.min(0), Q.max(0); fl = max([l for l in LEVELS if l <= lo[2] + 0.3], default=None)
        if fl is None: continue
        dx_, dy_ = hi[0] - lo[0], hi[1] - lo[1]
        if not (1.3 <= hi[2] - fl <= 2.3 and 1.2 <= dx_ * dy_ <= 30 and min(dx_, dy_) >= 1.0): continue
        for c, u0, u1, z0, z1 in TILES:
            if u0 <= (lo[0] + hi[0]) / 2 <= u1 and z0 <= fl + 0.5 < z1 and hi[1] < c and c - hi[1] < 9:
                SEATC.append((fl, c, (lo[0] + hi[0]) / 2, min(hi[1] + 0.15, c - 0.1)))
prr.shuffle(SEATC); nseat = 0; SEATED = []
for fl, c, u, y0 in SEATC:
    if nseat >= 6 or not SITTERS: break
    (bx, by) = proj(c, np.array([[u, y0, fl]]))[0][0]; s = kk * Dd / ((c + Dd) - y0)
    if any(abs(bx - d[1]) < 4.5 * s and abs(by - d[2]) < 3 * s for d in DRAW): continue
    nm = SITTERS[-1]; T_ = PEOP[nm]
    X0 = int(max(0, bx + T_['x0'] * s)); X1 = int(min(W - 1, bx + T_['x1'] * s)); Y0 = int(max(0, by - T_['h'] * s)); Y1 = int(min(H - 1, by))
    yy, xx = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; sy_ = scene_y(xx.ravel(), yy.ravel())
    if np.mean(sy_ <= y0 + 0.4) < 0.7: continue   # body must be in view, not behind a wall
    SITTERS.pop(); DRAW.append((y0, bx, by, s, nm, bool(prr.random() < 0.5))); nseat += 1; SEATED.append((round(fl, 1), round(u + 877, 1), round(y0, 1), nm))
print('seats found', len(SEATC), 'seated', SEATED, 'pairs', npair)
for y0, bx, by, s, nm, fl_ in sorted(DRAW, key=lambda d: d[0]):
    if draw_fig(axq, PEOP[nm], bx, by, s, y0, fl_): npeople += 1
# a few gulls over the river side of the roofs
for (u, z) in ((52.0, 74.0), (-30.0, 80.0)):
    (bx, by) = proj(CUTV[-1], np.array([[u, CUTV[-1], z]]))[0][0]
    draw_fig(axq, PEOP['seagulls flying'], bx, by, kk * 0.8, CUTV[-1] - 0.01, u < 0)
print('people drawn', npeople)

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
            if o['layer'].startswith('14') or o['kind'] == 'plant': continue   # v39: planting is drawn as CAD plants
            if o['layer'].startswith('11') and o['layer'].split('::')[-1] in ('seats + chairs', 'tables'): continue   # v39: cafe furniture removed in plans v80
            y = o['V'][:, 1]
            if not (y.min() < c < y.max()): continue
            g = sl(o['V'].astype(np.float64), o['F'], c)
            if g is None or g.is_empty: continue
            k = 'brick' if o['kind'] == 'ruin' else 'glass' if o['kind'] == 'glass' else 'pv' if o['kind'] == 'pv' else 'furn' if (o['grp'] == 'Furniture' or (o['layer'].startswith('11') and o['kind'] in ('furn', 'furnwood'))) else 'cut'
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
brick = unary_union([g for g, c_, l in CUT.get('brick', [])]).buffer(0).buffer(0.12, join_style=2).buffer(-0.12, join_style=2)   # v39: one clean wall section (no stone-joint notches)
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
        _dk.append((l, unary_union(ext)))
# v39 (Cindi): every object keeps its OWN poche outline - unit, room, lobby piece, core, stair flight, deck, beam, column, footing - never merged with its neighbours
def okey(l):
    p_ = l.split('::'); return '::'.join(p_[:3] if l.startswith('08') else p_[:2])
OBJC = collections.defaultdict(list)
for g, c_, l in CUT.get('cut', []):
    if l[:2] in ('07', '02'): continue
    OBJC[okey(l)].append(hollow(g, l))
OBJC = {k: unary_union(v).buffer(0.03, join_style=2).buffer(-0.03, join_style=2) for k, v in OBJC.items()}
cut = unary_union(list(OBJC.values()))
DECKC = collections.defaultdict(list)
for l, e in _dk: DECKC[okey(l)].append(e)
DECKC = {k: unary_union(v).buffer(0.03, join_style=2).buffer(-0.03, join_style=2).difference(cut) for k, v in DECKC.items()}
deckc = unary_union(list(DECKC.values()))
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
# v39 (Cindi): one footing at every grid number, centred on the grid line; white like the rest of the cut, merged into its outline
E = json.load(open('elevators.json')); SILL = E['sills']; ZT = E['top']; PIT = E['pit']
ecut = {c for c in CUTV if 40 < c < 42}
GX = [795.5, 825.5, 845.5, 865.5, 885.5, 905.5, 925.5, 955.5]; fu = [g - 877 for g in GX]
pits = [box(s_['x0'] + 0.5, PIT, s_['x1'] - 0.5, 0) for s_ in E['shafts'] if any(s_['y0'] < c < s_['y1'] for c in ecut)]
VOID = unary_union(pits + [brick]).buffer(0)
ftg = unary_union([box(u - 0.656, -3.5, u + 0.656, 0) for u in fu] + [box(u - 1.6875, -5.0, u + 1.6875, -3.5) for u in fu]).difference(VOID)   # v42: 25% thinner
grav = unary_union([Polygon([(u - 3.0, -5.75), (u + 3.0, -5.75), (u + 3.9, 0), (u - 3.9, 0)]) for u in fu]).difference(ftg).difference(VOID)
# all cut walls / decks / units / cores: white fill + ONE 1.3 pt outline, touching pieces merged (plan style)
def own(ax, g, lw):   # one white piece, one outline, per connected part of one object
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.geom_type != 'Polygon' or p.area < 0.06: continue
        patch(ax, p, fc='white', ec='none'); patch(ax, p, fc='none', ec=K, lw=lw, joinstyle='miter')
ax = L('Section cut/Platforms')
for k, g in DECKC.items(): own(ax, g, LW)
ax = L('Section cut/Units, rooms + cores')
for k, g in OBJC.items(): own(ax, g, LW)
ax = L('Section cut/Footings')
for u in fu: own(ax, ftg.intersection(box(u - 3, -6, u + 3, 0.01)), LW)
ax = L('Section cut/Beams + columns')   # v34: every cut beam/column = its own white box with a full border; v39: 25% heavier stroke
for p in getattr(structc, 'geoms', [structc]):
    if not p.is_empty: patch(ax, p, fc='white', ec='none'); patch(ax, p, fc='none', ec=K, lw=LW * 1.25, joinstyle='miter')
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
ax = L('Elevators/Equipment'); axr = L('Elevators/Ropes + cables'); axd = L('Elevators/Doors')
def R_(u0, z0, u1, z1, a=None, **kw): patch(a or ax, box(min(u0, u1), min(z0, z1), max(u0, u1), max(z0, z1)), **kw)
def LN(a, us, zs, **kw): x, y = P(np.asarray(us, float), np.asarray(zs, float)); a.plot(x, y, **kw)
def CIR(a, u, z, r, **kw): x, y = P(u, z); a.add_patch(Circle((x, y), r * kk, **kw))
EQ = dict(fc='white', ec=LG, lw=0.6); EQ2 = dict(fc='white', ec=LG, lw=0.4)
for s_ in E['shafts']:   # v39 (Cindi: "too thin, doesn't read realistically"): full-size car, cab, sling, machine, sheaves, weight, doors, pit
    if not any(s_['y0'] < c < s_['y1'] for c in ecut): continue
    west = s_['west']; i0, i1 = s_['x0'] + 0.5, s_['x1'] - 0.5; Wd = i1 - i0
    land = i0 if west else i1; dirn = 1 if west else -1
    U_ = lambda sv: land + dirn * np.asarray(sv, float)          # s = distance from the landing-side inner wall face
    def RS(s0, z0, s1, z1, a=None, **kw): R_(U_(s0), z0, U_(s1), z1, a=a, **kw)
    def LS(a, ss, zs, **kw): LN(a, U_(ss), zs, **kw)
    cwW = 0.95 if Wd < 7 else 1.15; car0 = 0.15; car1 = min(Wd - (0.3 + cwW + 0.35), 6.4)
    cw0 = Wd - 0.3 - cwW; cw1 = Wd - 0.3; scc = (car0 + car1) / 2; scw = (cw0 + cw1) / 2
    zc = SILL[3] if west else SILL[1]; zw = PIT + 1.9 + (SILL[-1] - zc)
    zroof = ZT - 0.5
    # guide rails behind the car and the weight (seen on the far shaft wall), pit to machine beam
    # v68 (Cindi 09:34): the rails are BEHIND the car/weight - stop them at the car (sling to safety plank) and at the weight, no line through the cab
    for sr in (scc - 0.08, scc + 0.08):
        for za, zb_ in ((PIT, zc - 1.05), (zc + 9.8, zroof - 3.4)): LS(ax, [sr, sr], [za, zb_], color=LG, lw=0.35)
    for sr in (cw0 + 0.1, cw1 - 0.1):
        for za, zb_ in ((PIT, zw), (zw + 7.8, zroof - 3.4)): LS(ax, [sr, sr], [za, zb_], color=LG, lw=0.35)
    # landing doors at every platform: sill, two sliding panels, hanger header
    for zs in SILL:
        RS(-0.35, zs - 0.18, 0.3, zs, a=axd, **EQ2)
        RS(0.0, zs, 0.1, zs + 7.0, a=axd, **EQ2); RS(0.12, zs, 0.22, zs + 7.0, a=axd, **EQ2)
        RS(0.0, zs + 7.0, 0.6, zs + 7.65, a=axd, **EQ2)
    # car: platform, cab (seen inside), cut back wall, telescopic car door, canopy, operator, light, handrail
    RS(car0, zc - 0.45, car1, zc, **EQ)
    RS(car0, zc, car1, zc + 8.0, fc='#F2F3F4', ec=LG, lw=0.6)
    RS(car1 - 0.15, zc, car1, zc + 8.0, **EQ2)
    RS(car0 + 0.02, zc, car0 + 0.1, zc + 7.0, **EQ2); RS(car0 + 0.12, zc, car0 + 0.2, zc + 7.0, **EQ2)
    RS(car0, zc + 8.0, car1, zc + 8.3, **EQ)
    RS(car0, zc + 8.3, car0 + 1.7, zc + 8.95, **EQ2)
    RS(scc - 0.6, zc + 7.85, scc + 0.6, zc + 7.95, fc='#C2D1DC', ec=LG, lw=0.3)
    RS(car1 - 0.4, zc + 3.0, car1 - 0.15, zc + 3.12, **EQ2); LS(ax, [car0 + 0.2, car1 - 0.15], [zc + 0.35, zc + 0.35], color=LG, lw=0.3)
    if not west:   # v68 (Cindi 09:34): a passenger in the east-core car (the lift she marked), her people style, drawn over the cab
        _pn = 'woman standing with a cup in her hands hero supporter k'; _T = PEOP[_pn]; _bx, _by = P(U_(scc - 0.6), zc)
        for it in _T['items']:
            sub = [[(sg[0],) + tuple((-p[0], p[1]) for p in sg[1:]) for sg in s__] for s__ in it['sub']]
            pth = tpath(sub, kk, float(_bx), float(_by))
            if pth is None: continue
            ax.add_patch(PathPatch(pth, fc='white' if it['fill'] is not None and min(it['fill']) > 0.9 else 'none', ec=LG if it['stroke'] is not None else 'none',
                                   lw=max(it['lw'] * kk * 72 / DPI, 0.3), joinstyle='round', capstyle='round', zorder=3))
    # sling: crosshead + safety plank with guide shoes on the rails, rope hitch on top
    RS(car0 + 0.25, zc + 9.0, car1 - 0.25, zc + 9.5, **EQ); RS(scc - 0.25, zc + 9.5, scc + 0.25, zc + 9.8, **EQ2)
    RS(car0 + 0.25, zc - 1.05, car1 - 0.25, zc - 0.55, **EQ)
    for zz in (zc + 9.0, zc - 1.05): RS(scc - 0.22, zz - 0.25, scc + 0.22, zz, **EQ2) if zz < zc else RS(scc - 0.22, zz + 0.5, scc + 0.22, zz + 0.75, **EQ2)
    LS(ax, [scc, scc], [zc + 8.95, zc + 9.0], color=LG, lw=0.4)
    # counterweight: frame, filler plates, hitch
    RS(cw0, zw, cw1, zw + 7.5, **EQ)
    for zf in np.arange(zw + 0.45, zw + 7.5, 0.45): LS(ax, [cw0, cw1], [zf, zf], color=LG, lw=0.3)
    RS(scw - 0.18, zw + 7.5, scw + 0.18, zw + 7.8, **EQ2)
    # machine at the top of the shaft: steel machine beams, gearless machine (housing + traction sheave + brake), deflector when needed
    d = scw - scc
    if d <= 3.2: r = d / 2; sm = scc + r; zs_ = zroof - 0.5 - r; r2 = None
    else: r = 1.05; sm = scc + r; zs_ = zroof - 0.5 - r; r2 = 0.6; sd = scw - r2; zd = zs_ + r - r2
    zb = zs_ - r - 1.25
    for sa, sb in ((0, scc - 0.3), (scc + 0.3, scw - 0.3), (scw + 0.3, Wd)): RS(sa, zb, sb, zb + 0.45, **EQ)
    RS(sm - r - 0.45, zb + 0.45, sm + r + 0.45, zs_ + 0.15, **EQ)
    for zf in np.linspace(zb + 0.75, zs_ - 0.1, 4): LS(ax, [sm - r - 0.45, sm + r + 0.45], [zf, zf], color=LG, lw=0.25)
    RS(sm + r + 0.45, zb + 0.45, sm + r + 0.95, zb + 1.25, **EQ2)
    CIR(ax, U_(sm), zs_, r, **EQ); CIR(ax, U_(sm), zs_, r - 0.13, fc='none', ec=LG, lw=0.3); CIR(ax, U_(sm), zs_, 0.22, **EQ2)
    if r2:
        RS(sd - 0.15, zb + 0.45, sd + 0.15, zd, **EQ2); CIR(ax, U_(sd), zd, r2, **EQ); CIR(ax, U_(sd), zd, 0.15, **EQ2)
    # hoist ropes (3): car hitch -> over the traction sheave (-> deflector) -> weight hitch
    th = np.linspace(np.pi, 0, 24)
    for dz in (-0.07, 0.0, 0.07):
        if r2 is None:
            sv = np.r_[scc + dz, scc + dz, sm + (r + 0.02 - dz) * np.cos(th) * -1 * -1, scw - dz, scw - dz]
            zv = np.r_[zc + 9.8, zs_, zs_ + (r + 0.02 - dz) * np.sin(th), zs_, zw + 7.8]
            sv[2:-2] = sm - (r + 0.02 - dz) * np.cos(np.linspace(0, np.pi, 24)); zv[2:-2] = zs_ + (r + 0.02 - dz) * np.sin(np.linspace(0, np.pi, 24))
        else:
            t1 = np.linspace(np.pi, np.pi / 2, 12); t2 = np.linspace(np.pi / 2, 0, 12)
            sv = np.r_[scc + dz, scc + dz, sm + (r + 0.02 - dz) * np.cos(t1), sd + (r2 + 0.02 - dz) * np.cos(t2), scw - dz]
            zv = np.r_[zc + 9.8, zs_, zs_ + (r + 0.02 - dz) * np.sin(t1), zd + (r2 + 0.02 - dz) * np.sin(t2), zw + 7.8]
        LS(axr, sv, zv, color=LG, lw=0.3)
    # wires below: compensation chain car -> pit loop -> weight; travelling cable car -> loop -> junction box on the shaft wall
    tt = np.linspace(0, np.pi, 30); hw = (scw - scc) / 2; zl = PIT + 1.2 + hw
    LS(axr, np.r_[scc, (scc + scw) / 2 - hw * np.cos(tt), scw], np.r_[zc - 1.3, zl - hw * np.sin(tt), zw], color=LG, lw=0.4, ls=(0, (2.5, 1.2)))
    zj = SILL[2] + 9.5; st0 = car0 + 0.6; rr = st0 / 2 + 0.05; zlo = min(zc - 1.3, zj) - abs(zc - 1.3 - zj) / 2 - 1.0
    LS(axr, np.r_[st0, st0, st0 / 2 + 0.05 - rr * np.cos(tt) * -1, 0.25, 0.25], np.r_[zc - 0.45, zlo + rr, zlo + rr - rr * np.sin(tt), zlo + rr, zj], color=LG, lw=0.4)
    RS(0.0, zj - 0.35, 0.35, zj + 0.35, **EQ2)
    # pit: spring buffers under car + weight, pit ladder on the landing wall
    for sb, wb in ((scc, 1.0), (scw, 0.7)):
        RS(sb - wb / 2, PIT, sb + wb / 2, PIT + 0.3, **EQ2)
        zz = np.linspace(PIT + 0.3, PIT + 1.7, 9); LS(ax, sb + np.where(np.arange(9) % 2, wb * 0.3, -wb * 0.3), zz, color=LG, lw=0.45)
        RS(sb - wb / 2, PIT + 1.7, sb + wb / 2, PIT + 1.85, **EQ2)
    for sr in (0.1, 0.55): LS(ax, [sr, sr], [PIT, PIT + 4.6], color=LG, lw=0.35)
    for zr in np.arange(PIT + 0.6, PIT + 4.6, 0.9): LS(ax, [0.1, 0.55], [zr, zr], color=LG, lw=0.35)
print('elevators done')

# ------------------------------------------------------------------ 5. ground: footings in gravel, soil, soil + gravel mix, bedrock (clean hatch, fading down the page)
ZPAGE = CZ - (H - H / 2 + SY) / kk
U0, U1 = sorted((U_of_px(-20), U_of_px(W + 20)))
Z_SOIL, Z_MIX = -6.0, -14.0
pitc = unary_union([g for g, c_, l in CUT.get('cut', []) if l.startswith('03') and g.bounds[1] < -1])
NOGO = unary_union([brick, pitc] + pits).buffer(0)
NOGO2 = unary_union([NOGO, ftg, grav])
fade = lambda z: np.clip((-np.asarray(z) / (-ZPAGE)) ** 1.1 * 0.88, 0, 0.9)
gr_all = box(U0, ZPAGE - 4, U1, 0).difference(NOGO)
patch(L('Ground/Fill'), gr_all, fc='white', ec='none')
# v43 (Cindi): her grunge texture right under the ground line, behind the footings + lift pits (dark at grade, fading down); mirrored tiles, no seams
_tx = np.asarray(Image.open('trees/ground_texture_v1.png').convert('L'))
_py0 = float(P(0.0, 0.0)[1]); _th = int(round((H - _py0) / 2)); _tw = int(round(_th * _tx.shape[1] / _tx.shape[0]))
_t1 = np.asarray(Image.fromarray(_tx).resize((_tw, _th), Image.LANCZOS)).astype(float); _t1 = 255 - (255 - _t1) * 0.6   # softer than the raw scan
_step = int(_tw * 0.62); _acc = np.zeros((_th, W // 2 + _tw)); _wsum = np.zeros_like(_acc); _rr = np.random.default_rng(3)
_ramp = np.minimum(1, np.minimum(np.arange(_tw) + 1, _tw - np.arange(_tw)) / ((_tw - _step) + 1e-9))[None, :]
for i, x_ in enumerate(range(-_tw // 3, W // 2, _step)):   # overlapping tiles, random flips, cross-faded: no seams, no mirror look
    t_ = _t1[:, ::-1] if _rr.random() < 0.5 else _t1; a_, b_ = max(0, x_), min(_acc.shape[1], x_ + _tw)
    _acc[:, a_:b_] += (t_ * _ramp)[:, a_ - x_:b_ - x_]; _wsum[:, a_:b_] += np.broadcast_to(_ramp, t_.shape)[:, a_ - x_:b_ - x_]
_row = (_acc / np.maximum(_wsum, 1e-6))[:, :W // 2]
GTEX_LIGHT = float(os.environ.get('GTEX_LIGHT', '0.5'))   # v69 (Cindi 8 Dec): ground gradient 50% lighter (its darkness halved toward white)
_row = (255 - (255 - _row) * (1 - GTEX_LIGHT)).astype(np.uint8)
GROUND_TINT = os.environ.get('GROUND_TINT', 'grey')   # v52 (Cindi): grey background back ('none' / 'green' / 'mossgrey' are the other options)
#   # v45 option (Cindi): 'green' = same texture recoloured in pastel greens
from matplotlib.colors import LinearSegmentedColormap
_cm = {'green': LinearSegmentedColormap.from_list('pg', ['#5E8A6C', '#9CBFA3', '#D5E6D3', '#FFFFFF']),
       'mossgrey': LinearSegmentedColormap.from_list('mg', ['#3E4A42', '#5D6F60', '#7F8F80', '#A7B1A6', '#D3D9D1', '#F4F6F3'])}.get(GROUND_TINT, 'gray')   # v47: darker green + grey + muted greens
_vmin = 120 if GROUND_TINT == 'mossgrey' else 0
GTEX_SCALE = float(os.environ.get('GTEX_SCALE', '1.0'))   # v64 tried 1.25 (Cindi 09:19), reverted 09:22: texture at its original size, top edge kept on the ground line (rest runs off the page)
if GROUND_TINT != 'none': L('Ground/Texture').imshow(_row, cmap=_cm, vmin=_vmin, vmax=255, extent=(0, W * GTEX_SCALE, _py0 + (H - _py0) * GTEX_SCALE, _py0), interpolation='none', aspect='auto', zorder=0)
for pg_ in pits: patch(L('Ground/Texture'), pg_, fc='white', ec='none', zorder=2)   # v46 (Cindi): no ground texture inside the lift pits
# v49 (Cindi): roots under every tree, drawn after her reference sheet (roots.py), far trees smaller (perspective), kept out of the masonry + pits
# v52 (Cindi "curation job"): roots only for the 5 trees nearest the cut, each one unique + very simple, hung straight under the
# drawn trunk (same screen x, flare as wide as the drawn trunk) and sized to the drawn tree
from roots import simple_roots
def _trunk(nm):   # drawn trunk width + centre of a species, measured on her drawing just above the base (drawing feet)
    ps = []
    for it in TREES[nm]['items']:
        if it['fill'] is None: continue
        p_ = tpath(it['sub'], 1.0, 0.0, 0.0)
        if p_ is None: continue
        ps += [Polygon(np.c_[q[:, 0], -q[:, 1]]).buffer(0) for q in p_.to_polygons() if len(q) > 2]
    band = unary_union(ps).intersection(box(-50, 0.4, 50, 1.4)); gs = [g for g in getattr(band, 'geoms', [band]) if g.area > 0]
    g = min(gs, key=lambda g: abs(g.centroid.x)); return g.bounds[2] - g.bounds[0], (g.bounds[0] + g.bounds[2]) / 2
_rreg = box(U0, ZPAGE, U1, -0.05).difference(NOGO); _TR = {}
ROOTS = sorted(ROOTS, key=lambda r: r['c'] - r['y0'])[:5]
for r in sorted(ROOTS, key=lambda r: r['y0']):   # far first; nearer roots on top
    if r['nm'] not in _TR: _TR[r['nm']] = _trunk(r['nm'])
    tw, tc = _TR[r['nm']]; tc = -tc if r['flip'] else tc
    u_ = U_of_px(r['bx'] + tc * r['f']); k_ = r['s'] / kk                      # page feet per tree foot
    body_ = simple_roots(int(abs(r['x0']) * 100) % 9973, r['nm'], r['hm'] * k_, min(tw, 3.0) * r['f'] / kk, wk=0.5, lk=0.65, slim=True)   # v62 (Cindi): thinner, smaller roots; v63: slim top + more forks
    body_ = affinity.translate(body_, u_, 0).intersection(_rreg)
    band_ = 'near' if r['c'] - r['y0'] < 8 else 'middle' if r['c'] - r['y0'] < 25 else 'far'
    if not body_.is_empty: patch(L('Ground/Roots/' + band_), body_, fc='white', ec=TSIL, lw=0.3, joinstyle='round')   # v62: much thinner outline (was 0.75)
print('roots', [(round(r['x0'] + 877, 1), round(r['c'] - r['y0'], 1), r['nm'], round(r['hm'])) for r in ROOTS])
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
from scipy.spatial import cKDTree
mp = poisson(mixr.buffer(-0.35), 1.25, 5)
pebbles(L('Ground/Soil + gravel'), mp, 0.16, 0.4, 6, lw=0.3)
pebbles(L('Ground/Gravel around footings'), poisson(grav.buffer(-0.1), 0.42, 7), 0.09, 0.17, 8, lw=0.28)
# bedrock: the packed stones Cindi liked (v26-v30), now from the mix layer down, never clipped flat, fading down the page
# v54 (Cindi): stones, not shards - mixed sizes (some boulders), rounded irregular outlines, a few cracks/facets for personality
rgb = np.random.default_rng(3); n = int(900 * (Z_MIX - ZPAGE + 8) / 17)
pts = np.c_[rgb.uniform(U0 - 3, U1 + 3, n), rgb.uniform(ZPAGE - 6, Z_MIX + 2, n)]
keep = np.ones(len(pts), bool)
for i in rgb.choice(len(pts), int(len(pts) * 0.12), replace=False):   # boulders: clear the seeds around some points -> bigger stones
    if keep[i]: d_ = np.hypot(*(pts - pts[i]).T); rb = rgb.uniform(1.0, 2.2); keep &= (d_ > rb) | (np.arange(len(pts)) == i)
pts = pts[keep]
cells = voronoi_diagram(MultiPoint([tuple(p) for p in pts]), envelope=box(U0 - 6, ZPAGE - 10, U1 + 6, Z_MIX + 8))
rock = wav(Z_MIX, 0.6, 2); paths = []; cols = []; cracks = []; ccols = []
def _chaikin(a, it=2):
    for _ in range(it):
        q = np.r_[a, a[:1]]; a = np.concatenate([np.c_[0.75 * q[:-1, 0] + 0.25 * q[1:, 0], 0.75 * q[:-1, 1] + 0.25 * q[1:, 1]], np.c_[0.25 * q[:-1, 0] + 0.75 * q[1:, 0], 0.25 * q[:-1, 1] + 0.75 * q[1:, 1]]], 1).reshape(-1, 2)
    return a
for cell in cells.geoms:
    cc = cell.centroid
    if cc.y > Z_MIX - 0.5 + rgb.normal(0, 1.2) or cc.y < ZPAGE - 6 or not (U0 - 3 < cc.x < U1 + 3): continue
    dd = np.clip((Z_MIX - 1 - cc.y) / 9.0, 0, 1)
    if rgb.random() > 0.3 + 0.7 * dd: continue
    sz = np.sqrt(cell.area); rr = sz * rgb.uniform(0.16, 0.3)   # bigger round-off on bigger stones
    st = cell.buffer(-(0.3 + 0.35 * (1 - dd) * rgb.random() + rr), join_style=1).buffer(rr, resolution=12, join_style=1).difference(NOGO)
    if st.is_empty or st.area < 0.12 or not rock.buffer(0.4).contains(st.centroid): continue
    for p in getattr(st, 'geoms', [st]):
        if p.geom_type != 'Polygon' or p.area < 0.1: continue
        a = np.array(p.simplify(0.05).exterior.coords)[:-1]; c0 = a.mean(0); th = np.arctan2(*(a - c0).T[::-1])
        k1, k2, ph1, ph2 = rgb.uniform(0.03, 0.08), rgb.uniform(0.02, 0.05), rgb.uniform(0, 6.3), rgb.uniform(0, 6.3)
        a = c0 + (a - c0) * (1 + k1 * np.sin(2 * th + ph1) + k2 * np.sin(3 * th + ph2))[:, None]   # lumpy, not geometric
        a = _chaikin(a, 2); a = np.r_[a, a[:1]]
        x, y = P(a[:, 0], a[:, 1]); paths.append(Path(np.c_[x, y], [Path.MOVETO] + [Path.LINETO] * (len(a) - 2) + [Path.CLOSEPOLY])); col_ = mix('#8B9097', fade(cc.y)); cols.append(col_)
        if p.area > 0.8 and rgb.random() < 0.35:   # a crack or a facet line on some stones
            m_ = len(a) - 1; i0 = rgb.integers(m_); e0 = a[i0]; tgt = c0 + (rgb.random(2) - 0.5) * np.sqrt(p.area) * 0.5
            t_ = np.linspace(0, rgb.uniform(0.45, 0.85), 6)[:, None]; ln = e0 + (tgt - e0) * t_ + rgb.normal(0, 0.05, (6, 2)) * (t_ > 0)
            cracks.append(np.c_[P(ln[:, 0], ln[:, 1])]); ccols.append(col_)
        elif p.area > 0.5 and rgb.random() < 0.25:   # a small pit/dimple
            r_ = np.sqrt(p.area) * rgb.uniform(0.05, 0.09); cp_ = c0 + (rgb.random(2) - 0.5) * np.sqrt(p.area) * 0.4; tt = np.linspace(0, 2 * np.pi, 14)
            cracks.append(np.c_[P(cp_[0] + r_ * np.cos(tt) * 1.3, cp_[1] + r_ * np.sin(tt))]); ccols.append(col_)
L('Ground/Bedrock').add_collection(PathCollection(paths, facecolors='white', edgecolors=cols, linewidths=0.45))
L('Ground/Bedrock').add_collection(LineCollection(cracks, colors=ccols, linewidths=0.3, capstyle='round'))
# v48 (Cindi): the ground line does not cut through the lift cores, it wraps around the outside of each pit
_pitout = [g_ for g_ in getattr(unary_union([pitc] + pits).buffer(0), 'geoms', [unary_union([pitc] + pits).buffer(0)]) if g_.bounds[1] < -1]
_gu = [U0]; _gz = [0.0]
for g_ in sorted(_pitout, key=lambda g: g.bounds[0]):
    a_, zb_, b_, _ = g_.bounds; _gu += [a_, a_, b_, b_]; _gz += [0.0, zb_, zb_, 0.0]
_gu.append(U1); _gz.append(0.0)
x, y = P(np.array(_gu), np.array(_gz)); L('Ground/Ground line').plot(x, y, color=K, lw=2.2, solid_capstyle='butt', solid_joinstyle='miter')   # v39: 50% thinner
print('ground line wraps', [tuple(round(v, 2) for v in g_.bounds) for g_ in _pitout])
print('ground done')

# ------------------------------------------------------------------ 6. grid + title
GX = [795.5, 825.5, 845.5, 865.5, 885.5, 905.5, 925.5, 955.5]
ax = L('Grid')
for i, g in enumerate(GX):
    u = g - 877; x, y = P([u, u], [-2, 70]); ax.plot(x, y, color='#B8BCC1', lw=0.36, dashes=(14, 3, 2, 3))
    bx, by = P(u, 74); ax.add_patch(Circle((bx, by), 1.6 * kk, fc='white', ec='#B8BCC1', lw=0.36))
    ax.text(bx, by, str(i + 1), ha='center', va='center', fontsize=8.7, family='Montserrat Medium', color='#8B9097')
FIG.setdefault('Title', None); f = plt.figure(figsize=(17, 11), dpi=DPI); f.patch.set_alpha(0); f.text(0.045, 0.925, TITLE, fontsize=32, family='Montserrat Medium', color=K, va='center'); FIG['Title'] = (f, None)

# v59 (Cindi 08:51): truck at the right bringing a blue 4-bed unit; behind it, far back and faded, a crawler crane lifting a pink private unit.
# Original drawings (figs/construction_fig.py -> trees/construction_v1.pkl + figs/Truck_v1.svg, figs/Crawler_Crane_v1.svg).
from matplotlib.patches import Polygon as MPoly
CON = pickle.load(open('trees/construction_v3.pkl', 'rb'))   # v61: truck cleaned, its unit in pure elevation
def draw_fig(ax, items, ox, oy, sc, sil, inn, corr, lws, fade=0.0, z0=1):
    for it in items:
        xy = np.array(it['xy'], float); xy = np.c_[ox + xy[:, 0] * sc, oy - xy[:, 1] * sc]
        if it['kind'] == 'poly': ax.add_patch(MPoly(xy, closed=True, fc=mix(it['fc'], fade), ec='none', zorder=z0))
        else:
            c, w = {'sil': (sil, lws[0]), 'in': (inn, lws[1]), 'corr': (corr, lws[2])}[it['role']]
            ax.plot(xy[:, 0], xy[:, 1], color=c, lw=w, solid_joinstyle='round', solid_capstyle='round', zorder=z0 + 1)
_tx0 = 4330.0; _, _ty = P(0.0, 0.0)          # truck on the ground line at the picture plane, right of the grid-1 end wall
draw_fig(L('Landscape/Construction/Truck'), CON['truck'], _tx0, float(_ty), kk, TSIL, LG, '#8E989F', (0.75, 0.5, 0.3))
# v65 (Cindi 09:22): small flock of birds where she marked (above grid 1-2, right of the crane boom), people's graphic style
for _b in pickle.load(open('trees/birds_v1.pkl', 'rb')):
    draw_fig(L('Landscape/Birds'), _b['items'], 4044.0 + (_b['dx'] - 3.2) * kk, 810.0 - _b['dz'] * kk, kk, TSIL, LG, LG, (0.6, 0.4, 0.3))
_cs = 12.0; _cx0 = 4760.0; _cy0 = H / 2 - SY + _cs * CZ   # crane ~290 ft from the eye: ground there sits at y = 2220 + 20 s
print('crane depth', round(kk * Dd / _cs, 1), 'ft from eye; truck px', _tx0, round(_tx0 + 33.5 * kk), 'ground', round(float(_ty)))
draw_fig(L('Landscape/Construction/Crane (far)'), CON['crane'], _cx0, _cy0, _cs, '#C2C6CB', '#D4D7DB', '#D9D2D4', (0.5, 0.33, 0.2), fade=0.35)

# v56 (Cindi): callout of the timber beam-column node at grid 8 / F4 (+36, where she marked it), built from the connection v3 3D model
# (callout/*_color_v2.png from cn/bw_callout.py --color: her original wood + shadows under the linework, silhouettes 1.5x inside lines, bolts + plates hairline).
# Box where she drew it (left of the section), assembled on top, exploded below, leader to the node.
# v57 (Cindi 08:45): whole callout 30% smaller, exploded view exploded 50% less (same piece scale), gap between the views halved,
# rounded corners on the box and the node marker, dash-dot strokes.
from matplotlib.patches import FancyBboxPatch
_hx0, _hx1, _hy0, _hy1 = 0.0300 * W, 0.14875 * W, 0.3488 * H, 0.7787 * H          # the box she drew (v56 size)
_pad0 = 0.045 * (_hx1 - _hx0); _sc0 = (_hx1 - _hx0 - 2 * _pad0) / 2249             # v56 drawing scale (assembled image 2249 px wide)
_gap0 = 314.0                                                                       # v56 clear gap between the two views, px
_sc = 0.7 * _sc0; _pad = 0.7 * _pad0; _gap = 0.5 * _gap0
_IMS = []
for _fn in ('callout/assembled_white_v4.png', 'callout/exploded_white_v4.png'):
    _rgb = np.array(Image.open(_fn).convert('RGB'))
    _IMS.append(np.dstack([_rgb, np.where(_rgb.min(2) >= 254, 0, 255).astype(np.uint8)]))   # paper left transparent
_cw = max(m.shape[1] for m in _IMS) * _sc; _chh = sum(m.shape[0] for m in _IMS) * _sc + _gap
_nx, _ny = P(78.5, 35.5); _ns = 2.6 * kk; print('callout node px', round(float(_nx)), round(float(_ny)))
_bx0 = _hx0; _bx1 = _bx0 + _cw + 2 * _pad; _by0 = float(_ny) - (_chh + 2 * _pad) / 2; _by1 = _by0 + _chh + 2 * _pad   # centred on the leader
print('callout box px', round(_bx0), round(_by0), round(_bx1), round(_by1), 'scale', round(_sc, 4))
_cf = L('Callout/Frame'); _cd = L('Callout/Detail'); _DASH = dict(linestyle=(0, (12, 6, 2, 6)))
_cf.add_patch(FancyBboxPatch((_bx0, _by0), _bx1 - _bx0, _by1 - _by0, boxstyle=f'round,pad=0,rounding_size={0.09 * (_bx1 - _bx0):.1f}', fc='white', ec='black', lw=0.7, zorder=1, **_DASH))
_cf.add_patch(FancyBboxPatch((_nx - _ns / 2, _ny - _ns / 2), _ns, _ns, boxstyle=f'round,pad=0,rounding_size={0.3 * _ns:.1f}', fc='none', ec='black', lw=0.7, zorder=2, **_DASH))
_cf.plot([_bx1, _nx - _ns / 2], [_ny, _ny], color='black', lw=0.7, solid_capstyle='butt', dash_capstyle='butt', zorder=2, dashes=(12, 6, 2, 6))   # v58: more open dash-dot
_y = _by0 + _pad
for _im in _IMS:
    _ih, _iw = _im.shape[:2]; _cx = (_bx0 + _bx1) / 2
    _cd.imshow(_im, interpolation='none', aspect='auto', zorder=3, extent=(_cx - _iw * _sc / 2, _cx + _iw * _sc / 2, _y + _ih * _sc, _y))
    _y += _ih * _sc + _gap

# ------------------------------------------------------------------ 7. one PDF page per layer -> merged PDF with nested layers
ORDER = [  # bottom -> top drawing order
    'Ground plane beyond/Fill', 'Landscape/Construction/Crane (far)', 'Existing masonry/Fill', 'Rooms F1-F2/Fill', 'Cores + elevators/Fill', 'Timber structure/Columns/Fill', 'Timber structure/Beams/Fill',
    'Platforms + floors/Fill', 'Units/Fill', 'Roofs + PV/Fill', 'Furniture/Fill',
    'Existing masonry/Grain', 'Timber structure/Columns/Grain', 'Timber structure/Beams/Grain', 'Units/Corrugation',
    'Rooms F1-F2/Glass', 'Units/Glass', 'Cores + elevators/Glass', 'Roofs + PV/Glass', 'Furniture/Glass', 'Platforms + floors/Glass',
    'Existing masonry/Lines', 'Furniture/Lines', 'Rooms F1-F2/Lines', 'Cores + elevators/Lines', 'Platforms + floors/Lines', 'Units/Lines', 'Roofs + PV/Lines',
    'Timber structure/Beams/Lines', 'Timber structure/Columns/Lines', 'Landscape/Trees', 'Landscape/People', 'Landscape/Birds', 'Landscape/CAD plants', 'Landscape/Construction/Truck', 'Grid',
    'Ground/Fill', 'Ground/Texture', 'Ground/Bedrock', 'Ground/Roots/far', 'Ground/Roots/middle', 'Ground/Roots/near', 'Ground/Soil + gravel', 'Ground/Soil', 'Ground/Gravel around footings', 'Ground/Foundations',
    'Section cut/Furniture', 'Section cut/Glass + PV', 'Section cut/Footings', 'Section cut/Platforms', 'Section cut/Units, rooms + cores', 'Section cut/Beams + columns', 'Section cut/Existing masonry',
    'Elevators/Ropes + cables', 'Elevators/Equipment', 'Elevators/Doors', 'Ground/Ground line', 'Callout/Frame', 'Callout/Detail', 'Title']
missing = [k for k in FIG if k not in ORDER]; assert not missing, missing
SHOW_ROOTS = os.environ.get('ROOTS', '1') == '1'   # v62 (Cindi 09:12): roots back on; v61 (Cindi 09:06): roots off to see how it looks (ROOTS=1 brings them back)
for nm in [k for k in FIG if k.startswith('Ground/') and k not in ('Ground/Fill', 'Ground/Texture', 'Ground/Bedrock', 'Ground/Ground line') and (SHOW_ROOTS is False or not k.startswith('Ground/Roots'))]:   # v53 (Cindi): bedrock stones back, nothing else;   # v39b (Cindi): no ground patterns at all
    plt.close(FIG[nm][0]); del FIG[nm]
from matplotlib.collections import Collection
for nm, (f_, a_) in FIG.items():   # v39b (Cindi): every line weight -50%
    if a_ is None: continue
    for art in list(a_.patches) + list(a_.lines) + list(a_.collections):
        lw_ = art.get_linewidth(); art.set_linewidth(np.asarray(lw_) * 0.5 if np.ndim(lw_) else lw_ * 0.5)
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
TOP = ['Title', 'Callout', 'Grid', 'Section cut', 'Elevators', 'Ground', 'Landscape', 'Timber structure', 'Platforms + floors', 'Units', 'Roofs + PV', 'Rooms F1-F2', 'Cores + elevators', 'Existing masonry', 'Furniture', 'Ground plane beyond']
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
