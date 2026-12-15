# Elevations v1 (Cindi, 7 Dec 2026): orthographic building elevation from Hostel_Whole_Building_v14_clean.3dm
# usage: python3 render.py v14.pkl S|N|E|W "South Elevation" out_stem
# orientation: Rhino true north = +x, west (Manhattan) = +y  ->  south view looks +x with east (-y) on the right, etc.
# style = Long Section A: palette fills, unit colours, corrugated polycarbonate ribs, ruin stone pieces with fine joints,
#         Frost Blue stair glass, her 1/8" trees (solid white, grey silhouette) + people, grey ground texture, title only.
import sys, os, pickle, collections, numpy as np, numba
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'

SRC, STEP, STEM = sys.argv[1], int(sys.argv[2]), sys.argv[3]
SS = int(os.environ.get('SS','2')); PAGE_W, PAGE_H = 3400, 2200; W, H = PAGE_W * SS, PAGE_H * SS
O = pickle.load(open(SRC, 'rb'))
SKINC = {'#c2d1dc', '#c5d6c6', '#ddb7bf', '#e9e2d5', '#dce8db'}
IVORY = {'#e3d9c8': '#EFEADF', '#c9b79f': '#E2DBCB'}
def classify(o):
    L = o['layer']; c = o['col'].lower(); last = L.split('::')[-1].lower(); e = np.ptp(o['V'], 0)
    if L.startswith('09') or L.startswith('14'): return None
    if L.startswith('01'): return os.environ.get('RUINCOL','#E9EBEE'), 'ruin'
    if L.startswith('02'): return ('#C9B79F', 'column') if e[2] > max(e[0], e[1]) else ('#DDD1BF', 'beam')
    if L.startswith('03'): return ('#6E767F', 'rail') if 'railing' in last else ('#F6F7F8', 'core')
    if L.startswith('07'): return '#EEE8DF', 'deck'
    if L.startswith('12'): return ('#AEBBC8', 'pv') if 'panel' in last else ('#9AA1A9', 'rack')
    if L.startswith('13'): return ('#C2D1DC', 'glass') if 'glass' in last else ('#F4F5F6', 'mullion')
    if 'glass' in last and c in ('#c2d1dc', '#dde8f1'): return '#C2D1DC', 'glass'
    if L.startswith('08') and last == 'shell':
        if c in SKINC: return c.upper(), 'skin'
        if c == '#dde8f1': return '#C2D1DC', 'glass'
        return IVORY.get(c, c.upper()), 'unitwood'
    if L.startswith('11') and 'planting' in last: return '#C5D3C4', 'plant'
    return IVORY.get(c, c.upper()), 'misc'

def stage(o):
    L = o['layer']
    if L.startswith('01'): return 1
    if L.startswith(('02', '03', '13')): return 2
    if L.startswith(('07', '04', '05')): return 3
    if L.startswith('08'):
        if 'furniture' in L.lower(): return 99
        return 4 if ('F3' in L or 'F4' in L) else 5
    if L.startswith('12'): return 5
    return 99
DVc = np.array([float(v) for v in os.environ.get('DV','1,1,-0.85').split(',')]); DV = DVc / np.linalg.norm(DVc)
UV = np.cross(DV, [0, 0, 1.0]); UV /= np.linalg.norm(UV); VV = np.cross(UV, DV)
TV = []; TO = []; KIND = []; COL = []; ALLV = []
for o in O:
    st = stage(o)
    if st == 99: continue
    k = classify(o)
    if k is None: continue
    ALLV.append(o['V'])
    if st > STEP: continue
    V = o['V'].astype(np.float64)[o['F']]
    TV.append(V); TO.append(np.full(len(V), len(KIND))); KIND.append(k[1]); COL.append(k[0])
TV = np.concatenate(TV); TO = np.concatenate(TO); KIND = np.array(KIND); COL = np.array(COL)
N = np.cross(TV[:, 1] - TV[:, 0], TV[:, 2] - TV[:, 0]); A = np.linalg.norm(N, axis=1); ok = A > 1e-10
TV, TO, N, A = TV[ok], TO[ok], N[ok], A[ok]; N /= A[:, None]
N = N * np.where((N @ DV) > 0, -1, 1)[:, None]
DP = (N * TV[:, 0]).sum(1)
kt = KIND[TO]; ct = COL[TO]
grp = np.where(kt == 'ruin', TO, -1)
ckey = np.unique(ct, return_inverse=True)[1]
key = np.c_[grp, np.where(kt == 'ruin', 0, ckey), np.round(N * 40).astype(int), np.round(DP * 8).astype(int)]
_, FAC = np.unique(key, axis=0, return_inverse=True); FAC = FAC.reshape(-1).astype(np.int32)
NF = FAC.max() + 1
FK = np.empty(NF, object); FC = np.empty(NF, object); FN = np.zeros((NF, 3))
FK[FAC] = kt; FC[FAC] = ct; FN[FAC] = N
# fixed framing from the FULL model so all steps line up
AV = np.concatenate(ALLV); au = AV @ UV; av = AV @ VV
U0, U1 = np.percentile(au, [0.2, 99.8]); V0, V1 = np.percentile(av, [0.2, 99.8])
PX = min(W * 0.80 / (U1 - U0), H * 0.80 / (V1 - V0 + 40))
UC = (U0 + U1) / 2; VC = (V0 + V1) / 2 + 12
def SX(uu): return W / 2 + (uu - UC) * PX
def SY(vv): return H / 2 - (vv - VC) * PX
sx = SX(TV @ UV); sy = SY(TV @ VV); d = TV @ DV
@numba.njit(cache=True)
def raster(sx, sy, d, fid, zb, ib):
    Hh, Ww = zb.shape
    for t in range(sx.shape[0]):
        x0, x1, x2 = sx[t, 0], sx[t, 1], sx[t, 2]; y0, y1, y2 = sy[t, 0], sy[t, 1], sy[t, 2]
        ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-9: continue
        xa = max(int(np.floor(min(x0, x1, x2))), 0); xb = min(int(np.ceil(max(x0, x1, x2))), Ww - 1)
        ya = max(int(np.floor(min(y0, y1, y2))), 0); yb = min(int(np.ceil(max(y0, y1, y2))), Hh - 1)
        for py in range(ya, yb + 1):
            fy = py + 0.5
            for px in range(xa, xb + 1):
                fx = px + 0.5
                w0 = ((x1 - fx) * (y2 - fy) - (x2 - fx) * (y1 - fy)) / ar
                w1 = ((x2 - fx) * (y0 - fy) - (x0 - fx) * (y2 - fy)) / ar
                w2 = 1.0 - w0 - w1
                if w0 < -1e-7 or w1 < -1e-7 or w2 < -1e-7: continue
                dd = w0 * d[t, 0] + w1 * d[t, 1] + w2 * d[t, 2]
                if dd < zb[py, px]:
                    zb[py, px] = dd; ib[py, px] = fid[t]

glass = kt == 'glass'
def run(mask):
    zb = np.full((H, W), np.inf, np.float64); ib = np.full((H, W), -1, np.int32)
    raster(sx[mask], sy[mask], d[mask], FAC[mask], zb, ib); return zb, ib
ZO, IO = run(~glass); ZG, IG = run(glass) if glass.any() else (np.full((H, W), np.inf), np.full((H, W), -1, np.int32))
IG[ZG >= ZO] = -1
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)

FCOL = np.array([rgb(c) for c in FC]); FKIND = FK
img = np.full((H, W, 3), 255.0)
m = IO >= 0; img[m] = FCOL[IO[m]]
yy, xx = np.nonzero(m); fk = FKIND[IO[m]]; fn = FN[IO[m]]
# soft light: tops brightest, the two side families a touch darker (keeps the page-30 lightness)
Ld = np.array([-0.35, 0.55, 0.76]); Ld /= np.linalg.norm(Ld)
sh = 0.86 + 0.14 * np.clip(fn @ Ld, 0, 1)
img[yy, xx] *= sh[:, None]
# grain speckle (timber + stone), as the elevation
rng = np.random.default_rng(7)
for kd, rate, cols, p in (('beam', 0.012, ['#B5A386', '#F3EEE6'], [0.6, 0.4]), ('column', 0.012, ['#9E8865', '#EFE8DC'], [0.6, 0.4]),
                          ('ruin', 0.006, ['#8E949B', '#A7ADB3', '#C3C8CD', '#FFFFFF'], [0.3, 0.35, 0.2, 0.15])):
    sel = np.nonzero(fk == kd)[0]; n = int(len(sel) * rate)
    if n == 0: continue
    s = rng.choice(sel, n, replace=False); cc = np.array([rgb(c) for c in cols])[rng.choice(len(cols), n, p=p)]
    img[yy[s], xx[s]] = img[yy[s], xx[s]] * 0.2 + cc * 0.8
# PASTEL v2 (Cindi 11:05): softer, lighter colours - lift toward white and ease saturation (ruin keeps its stone grey)
nr = fk != 'ruin'
cpx = img[yy[nr], xx[nr]]; lum = cpx.mean(1, keepdims=True)
cpx = lum + (cpx - lum) * 0.8
img[yy[nr], xx[nr]] = cpx * 0.7 + 255 * 0.3
# GRAIN v2 (Cindi 11:05): grainy masonry - fine noise + dense speckle on the ruin
rs = fk == 'ruin'
g = np.random.default_rng(5).normal(0, 1, rs.sum())
img[yy[rs], xx[rs]] *= (1 + 0.045 * g)[:, None]
sel = np.nonzero(rs)[0]; n = int(len(sel) * 0.06)
s_ = np.random.default_rng(9).choice(sel, n, replace=False)
cc = np.array([rgb(c) for c in ['#8E949B', '#A7ADB3', '#C3C8CD', '#FFFFFF']])[np.random.default_rng(10).choice(4, n, p=[0.3, 0.35, 0.2, 0.15])]
img[yy[s_], xx[s_]] = img[yy[s_], xx[s_]] * 0.35 + cc * 0.65
gm = IG >= 0
img[gm] = img[gm] * 0.45 + rgb('#C2D1DC') * 0.55
def edges(I, Z):
    out = np.zeros((H, W), np.uint8)   # 0 none, 1 ruin joint, 2 crease, 3 outline
    for (a, b) in (((slice(None), slice(1, None)), (slice(None), slice(None, -1))), ((slice(1, None), slice(None)), (slice(None, -1), slice(None)))):
        ia, ib_ = I[a], I[b]; diff = ia != ib_
        za, zb_ = Z[a], Z[b]
        bg = (ia < 0) | (ib_ < 0)
        jump = np.abs(np.where(bg, 1e9, za - zb_)) > 1.0
        ruinpair = (~bg) & (FKIND[np.maximum(ia, 0)] == 'ruin') & (FKIND[np.maximum(ib_, 0)] == 'ruin')
        lvl = np.where(bg | jump, 3, np.where(ruinpair, 1, 2)).astype(np.uint8) * diff
        tgt = out[a]; np.maximum(tgt, lvl, out=tgt)
    return out
EO = edges(IO, ZO); EG = edges(np.where(gm, IG, -1), np.where(gm, ZG, np.inf)); EG[EG == 1] = 2
E = np.maximum(EO, EG)
import cv2
def thick(mask, r): return cv2.dilate(mask.astype(np.uint8), np.ones((r, r), np.uint8)).astype(bool) if r > 1 else mask
LC = {1: ('#C3C8CD', 1), 2: ('#9AA0A7', 2), 3: ('#5F666E', 3)}
for lv in (1, 2, 3):
    c, r = LC[lv]; mk = thick(E == lv, r); img[mk] = rgb(c)
print('lines')

TREES = pickle.load(open(HERE + 'trees/6edfe517-fdc1-475f-8651-2abfd919d56f.pkl', 'rb'))
OKT = ['Large deciduous 18 m', 'Pine 15 m', 'Birch 14 m']
TSIL = '#8E949B'; LG = '#B4B9BF'
def tpath(sub, f, bx, by, flip=False):
    vs = []; cs = []
    for s_ in sub:
        for seg in s_:
            pts = [((-p[0] if flip else p[0]), p[1]) for p in seg[1:]]
            if seg[0] == 'M': vs.append(pts[0]); cs.append(Path.MOVETO)
            elif seg[0] == 'L': vs.append(pts[0]); cs.append(Path.LINETO)
            elif seg[0] == 'C': vs += pts; cs += [Path.CURVE4] * 3
            elif seg[0] == 'Z' and vs: vs.append(vs[-1]); cs.append(Path.CLOSEPOLY)
    if not vs: return None
    a = np.array(vs, float); return Path(np.c_[bx + a[:, 0] * f, by - a[:, 1] * f], cs)
def stamp(T_, bx, by, f, depth, flip=False, tree=True):
    """draw one figure (feet->px factor f, base at bx,by) where the scene is farther than depth"""
    x0 = int(bx + min(T_['x0'], -T_['x1']) * f) - 6; x1 = int(bx + max(T_['x1'], -T_['x0']) * f) + 6
    y0 = int(by - T_['h'] * f) - 6; y1 = int(by) + 6
    x0c, x1c, y0c, y1c = max(x0, 0), min(x1, W), max(y0, 0), min(y1, H)
    if x1c <= x0c or y1c <= y0c: return False
    w_, h_ = x1 - x0, y1 - y0
    def draw(fill_on):
        fig = plt.figure(figsize=(w_ / 100, h_ / 100), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.axis('off')
        fig.patch.set_alpha(0)
        for it in T_['items']:
            pth = tpath(it['sub'], f, bx, by, flip)
            if pth is None: continue
            lw = max(it['lw'] * f * 72 / 100 * 1.3, 1.4); sil = it['fill'] is not None and min(it['fill']) > 0.9
            if tree:
                pp = PathPatch(pth, fc='white' if (sil and fill_on) else 'none', ec=TSIL if sil else (LG if it['stroke'] is not None else 'none'), lw=lw * (1.5 if sil else 1.0), joinstyle='round', capstyle='round')
            else:
                pp = PathPatch(pth, fc='white' if it['fill'] is not None and min(it['fill']) > 0.9 else 'none', ec='#8E949B' if it['stroke'] is not None else 'none', lw=max(lw, 0.9), joinstyle='round', capstyle='round')
            ax.add_patch(pp)
        fig.canvas.draw(); a = np.asarray(fig.canvas.buffer_rgba()).astype(float); plt.close(fig)
        return a[:h_, :w_][y0c - y0:y1c - y0, x0c - x0:x1c - x0]
    sub = draw(True)
    if tree:   # v2 (Cindi): see-through (outline only) wherever the tree crosses the building, solid white against the sky
        thin = draw(False); bld = np.isfinite(ZO[y0c:y1c, x0c:x1c]) | (IG[y0c:y1c, x0c:x1c] >= 0)
        sub = np.where(bld[..., None], thin, sub)
    al = sub[..., 3:4] / 255.0
    vis = (ZO[y0c:y1c, x0c:x1c] > depth) & ~((IG[y0c:y1c, x0c:x1c] >= 0) & (ZG[y0c:y1c, x0c:x1c] < depth))
    al = al * vis[..., None]
    img[y0c:y1c, x0c:x1c] = img[y0c:y1c, x0c:x1c] * (1 - al) + sub[..., :3] * al
    return True

if STEP >= 6:
    TPOS = []
    for o in O:
        if not o['layer'].startswith('09'): continue
        V = o['V'].astype(float); low = V[V[:, 2] < 1.0]; b = (low if len(low) else V)[:, :2].mean(0)
        TPOS.append((b[0], b[1], float(V[:, 2].max()), float(max(np.ptp(V[:, 0]), np.ptp(V[:, 1])))))
    used = collections.Counter(); ntree = 0
    for (tx, ty, hm, wm) in sorted(TPOS, key=lambda t: -(np.array([t[0], t[1], 0]) @ DV)):
        nm = min(OKT, key=lambda k: abs(np.log(TREES[k]['h'] / hm)) + 0.6 * abs(np.log(TREES[k]['w'] / max(wm, 5))) + 0.25 * used[k]); used[nm] += 1
        T_ = TREES[nm]; p = np.array([tx, ty, 0.0]); f = PX * hm / T_['h'] * 0.85
        if stamp(T_, SX(p @ UV), SY(p @ VV), f, p @ DV + DV[2] * hm * 0.5, flip=(ntree % 2 == 1)): ntree += 1
    print('trees', ntree)
out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((PAGE_W, PAGE_H), Image.LANCZOS)
out.save(STEM + '.png')
import json
TP = []
for o in O:
    if not o['layer'].startswith('09'): continue
    V = o['V'].astype(float); low = V[V[:, 2] < 1.0]; b = (low if len(low) else V)[:, :2].mean(0)
    p = np.array([b[0], b[1], 0.0]); TP.append([float(SX(p @ UV)) / SS, float(SY(p @ VV)) / SS, float(p @ DV), float(V[:, 2].max())])
zs = np.where(np.isfinite(ZO), ZO, 1e9)[::SS, ::SS]
np.save(STEM + '_z.npy', zs.astype(np.float32))
json.dump(dict(trees=TP, pxft=float(PX) / SS, dvz=float(DV[2]), vvz=float(VV[2])), open(STEM + '_cam.json', 'w'))
mk = Image.fromarray(((IO >= 0) | (IG >= 0)).astype(np.uint8) * 255).resize((PAGE_W, PAGE_H), Image.LANCZOS); mk.save(STEM + '_mask.png'); print('saved', STEM)
