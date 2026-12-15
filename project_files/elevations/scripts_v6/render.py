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
SRC, VIEW, TITLE, STEM = sys.argv[1:5]
SS = 2; PAGE_W, PAGE_H = 3840, 2485; W, H = PAGE_W * SS, PAGE_H * SS
PXFT = PAGE_W / 17.0 / 16.0 * SS          # 1/16" = 1'-0" on the 17x11 sheet (same scale as Long Section A)
GROUND_Y = int(H * 0.80)
# view frame: screen u (right), depth d (away from viewer)
FR = {'S': (np.array([0, -1, 0]), np.array([1, 0, 0])), 'N': (np.array([0, 1, 0]), np.array([-1, 0, 0])),
      'E': (np.array([1, 0, 0]), np.array([0, 1, 0])), 'W': (np.array([-1, 0, 0]), np.array([0, -1, 0]))}
UV, DV = FR[VIEW]
O = pickle.load(open(SRC, 'rb'))
SKINC = {'#c2d1dc', '#c5d6c6', '#ddb7bf', '#e9e2d5', '#dce8db'}
IVORY = {'#e3d9c8': '#EFEADF', '#c9b79f': '#E2DBCB'}
def classify(o):
    L = o['layer']; c = o['col'].lower(); last = L.split('::')[-1].lower(); e = np.ptp(o['V'], 0)
    if L.startswith('09') or L.startswith('14'): return None
    if L.startswith('01'): return '#E9EBEE', 'ruin'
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
# ---------------------------------------------------------------- triangles
TV = []; TO = []; KIND = []; COL = []
for i, o in enumerate(O):
    k = classify(o)
    if k is None: continue
    V = o['V'].astype(np.float64)[o['F']]
    TV.append(V); TO.append(np.full(len(V), len(KIND))); KIND.append(k[1]); COL.append(k[0])
TV = np.concatenate(TV); TO = np.concatenate(TO); KIND = np.array(KIND); COL = np.array(COL)
N = np.cross(TV[:, 1] - TV[:, 0], TV[:, 2] - TV[:, 0]); A = np.linalg.norm(N, axis=1); ok = A > 1e-10
TV, TO, N, A = TV[ok], TO[ok], N[ok], A[ok]; N /= A[:, None]
N = N * np.where((N @ DV) > 0, -1, 1)[:, None]          # face the viewer
DP = (N * TV[:, 0]).sum(1)
# facet ids: ruin keeps every stone piece; everything else merges coplanar pieces of the same colour (no seam lines)
kt = KIND[TO]; ct = COL[TO]
grp = np.where(kt == 'ruin', TO, -1)
ckey = np.unique(ct, return_inverse=True)[1]
key = np.c_[grp, np.where(kt == 'ruin', 0, ckey), np.round(N * 40).astype(int), np.round(DP * 8).astype(int)]
_, FAC = np.unique(key, axis=0, return_inverse=True); FAC = FAC.reshape(-1).astype(np.int32)
NF = FAC.max() + 1
FK = np.empty(NF, object); FC = np.empty(NF, object); FN = np.zeros((NF, 3)); FO = np.zeros(NF, int)
FK[FAC] = kt; FC[FAC] = ct; FN[FAC] = N; FO[FAC] = TO
print('tris', len(TV), 'facets', NF)
# ---------------------------------------------------------------- projection
u = TV @ UV; z = TV[..., 2]; d = TV @ DV
U0 = float(np.percentile(u[kt == 'ruin'], 0.1)); U1 = float(np.percentile(u[kt == 'ruin'], 99.9)); UC = (U0 + U1) / 2
def X(uu): return W / 2 + (uu - UC) * PXFT
def Y(zz): return GROUND_Y - zz * PXFT
sx = X(u); sy = Y(z)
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
ZO, IO = run(~glass); ZG, IG = run(glass)
IG[ZG >= ZO] = -1
print('rendered')
# ---------------------------------------------------------------- fills
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
FCOL = np.array([rgb(c) for c in FC]); FKIND = FK
img = np.full((H, W, 3), 255.0)
m = IO >= 0; img[m] = FCOL[IO[m]]
yy, xx = np.nonzero(m)
uw = UC + (xx + 0.5 - W / 2) / PXFT
fk = FKIND[IO[m]]; fn = FN[IO[m]]
facing = np.abs(fn @ DV) > 0.9
# corrugated polycarbonate: soft wave + a darker rib every 0.6 ft on unit skins facing the viewer
sk = (fk == 'skin') & facing
ph = (uw[sk] / 0.6) % 1.0
wave = 1 - 0.045 * np.cos(2 * np.pi * ph); rib = np.where(ph < 0.07, 0.86, 1.0)
img[yy[sk], xx[sk]] *= (wave * rib)[:, None]
# PV: cell grid (lighter lines) on the tilted panels
pv = fk == 'pv'
zw = (GROUND_Y - (yy[pv] + 0.5)) / PXFT
cell = (((uw[pv] / 3.25) % 1.0) < 0.04) | (((zw / 1.4) % 1.0) < 0.07)
img[yy[pv][cell], xx[pv][cell]] = rgb('#D6DEE6')
# timber grain speckle on beams + columns, stone grain on the ruin (as Long Section A)
rng = np.random.default_rng(7)
for kd, rate, cols, p in (('beam', 0.012, ['#B5A386', '#F3EEE6'], [0.6, 0.4]), ('column', 0.012, ['#9E8865', '#EFE8DC'], [0.6, 0.4]),
                          ('ruin', 0.006, ['#8E949B', '#A7ADB3', '#C3C8CD', '#FFFFFF'], [0.3, 0.35, 0.2, 0.15])):
    sel = np.nonzero(fk == kd)[0]; n = int(len(sel) * rate)
    if n == 0: continue
    s = rng.choice(sel, n, replace=False); cc = np.array([rgb(c) for c in cols])[rng.choice(len(cols), n, p=p)]
    sz = rng.choice([1, 1, 2, 3], n) if kd == 'ruin' else np.ones(n, int)
    for r_ in (1, 2, 3):
        q = s[sz >= r_]; qc = cc[sz >= r_]
        for dy in range(r_):
            for dx in range(r_):
                Y_ = np.clip(yy[q] + dy, 0, H - 1); X_ = np.clip(xx[q] + dx, 0, W - 1)
                img[Y_, X_] = img[Y_, X_] * 0.2 + qc * 0.8
# glass over what is behind it
gm = IG >= 0
img[gm] = img[gm] * 0.45 + rgb('#C2D1DC') * 0.55
print('fills')
# ---------------------------------------------------------------- lines (true creases + outlines from the facet ids)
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
# ---------------------------------------------------------------- v5 (Cindi 14 Dec): pale blue sky, a touch deeper at the top of the page
SKYT = os.environ.get('SKY_TOP', '#DCE8F2'); SKYB = os.environ.get('SKY_BOT', '#F1F6FA')
_t = np.clip(np.arange(H) / GROUND_Y, 0, 1)[:, None]
SKYC = (rgb(SKYT) * (1 - _t) + rgb(SKYB) * _t)[:, None, :] * np.ones((1, W, 1))
SKYM = ~np.isfinite(ZO) & (IG < 0); SKYM[GROUND_Y:] = False
img[SKYM] = SKYC[SKYM]
# ---------------------------------------------------------------- v2 (Cindi): light context from the SITE MODEL (Design V Site Model_pines_2.1_v12,
# plan coords, x - 877 = this model): island + Manhattan/Queens buildings and the park pines behind the building, pale fill + light
# hairlines, lighter with distance; only where the sky shows (never over the building or below the ground line)
if len(sys.argv) > 5:
    S_ = pickle.load(open(sys.argv[5], 'rb'))
    dfront = float(np.percentile(d[kt == 'ruin'], 0.5))
    uL = UC - (W / 2) / PXFT - 20; uR = UC + (W / 2) / PXFT + 20
    CT = []; CO = []; CK = []
    for i, o in enumerate(S_):
        V = o['V'].astype(np.float64); uu = V @ UV; dd_ = V @ DV
        if uu.max() < uL or uu.min() > uR or dd_.max() < dfront + 2: continue
        if 'PINE' in o['layer'] and os.environ.get('CTX_PINES', '0') != '1': continue   # v3 (Cindi): background pines removed
        T = V[o['F']]; CT.append(T); CO.append(np.full(len(T), len(CK))); CK.append('tree' if 'PINE' in o['layer'] else 'bld')
    if not CT: CT = [np.zeros((0, 3, 3))]; CO = [np.zeros(0, int)]   # nothing behind (north view looks over the water)
    CT = np.concatenate(CT); CO = np.concatenate(CO).astype(int); CK = np.array(CK + ['bld'])
    keep = (CT @ DV).mean(1) > dfront + 2; CT, CO = CT[keep], CO[keep]
    cN = np.cross(CT[:, 1] - CT[:, 0], CT[:, 2] - CT[:, 0]); cA = np.linalg.norm(cN, axis=1); ok_ = cA > 1e-9; CT, CO, cN = CT[ok_], CO[ok_], cN[ok_] / cA[ok_, None]
    cN = cN * np.where((cN @ DV) > 0, -1, 1)[:, None]
    ck = np.c_[CO, np.where(CK[CO] == 'tree', 0, np.round(cN * 6).astype(int).T).T if False else np.where((CK[CO] == 'tree')[:, None], 0, np.round(cN * 6).astype(int))]
    if len(CT) == 0: ck = np.zeros((0, 4), int)
    _, CF = np.unique(ck, axis=0, return_inverse=True); CF = CF.reshape(-1).astype(np.int32)
    CFK = np.empty(CF.max() + 1 if len(CF) else 1, object); CFK[CF] = CK[CO]
    ZC = np.full((H, W), np.inf); IC = np.full((H, W), -1, np.int32)
    raster(X(CT @ UV), Y(CT[..., 2]), CT @ DV, CF, ZC, IC)
    sky = ~np.isfinite(ZO) & (IG < 0); sky[GROUND_Y:] = False
    cm = (IC >= 0) & sky
    far = np.clip((ZC - dfront) / 1500.0, 0, 1)
    istree = np.zeros((H, W), bool); istree[IC >= 0] = CFK[IC[IC >= 0]] == 'tree'
    base = np.where(istree[..., None], rgb('#F2F5F1'), rgb('#F1F2F4'))
    topf = np.clip((Y(70) - np.arange(H)) / (Y(70) - Y(130)), 0, 1)[:, None] * np.ones((1, W))   # fades out toward the top of the page
    kf = np.clip(0.25 + 0.45 * far + 0.75 * topf, 0, 1)
    img[cm] = (base * (1 - kf[..., None]) + SKYC * kf[..., None])[cm]
    ce = np.zeros((H, W), bool)
    for (p, q) in (((slice(None), slice(1, None)), (slice(None), slice(None, -1))), ((slice(1, None), slice(None)), (slice(None, -1), slice(None)))):
        ce[p] |= (IC[p] != IC[q]) & ((IC[p] >= 0) | (IC[q] >= 0))
    ce = thick(ce, 2) & sky
    lc = rgb('#CDD2D7'); fe = np.clip(0.15 + 0.5 * far + 0.85 * topf, 0, 1)[ce][:, None]
    img[ce] = lc * (1 - fe) + SKYC[ce] * fe
    print('context tris', len(CT))
# ---------------------------------------------------------------- trees + people (her 1/8" drawings), depth-correct
TREES = pickle.load(open(HERE + '../trees/6edfe517-fdc1-475f-8651-2abfd919d56f.pkl', 'rb'))
PEOP = pickle.load(open(HERE + '../trees/60fc705b-3d5e-49df-a8a7-a8cb28cd6060.pkl', 'rb'))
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
            lw = max(it['lw'] * f * 72 / 100 * 0.6, 0.5); sil = it['fill'] is not None and min(it['fill']) > 0.9
            if tree and not fill_on:   # v4 (all four views): over the building only a thin light silhouette, no inside lines
                if not sil: continue
                pp = PathPatch(pth, fc='none', ec=LG, lw=lw, joinstyle='round', capstyle='round')
            elif tree:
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
TPOS = []
for o in O:
    if not o['layer'].startswith('09'): continue
    V = o['V'].astype(float); low = V[V[:, 2] < 1.0]; b = (low if len(low) else V)[:, :2].mean(0)
    TPOS.append((b[0], b[1], float(V[:, 2].max()), float(max(np.ptp(V[:, 0]), np.ptp(V[:, 1])))))
TGROW = {940.6: 1.5, 888.3: 1.3}
TPOS.append((-17.0, 36.5, 70.0, 15.8))   # Cindi's v44 sketch pine (Long Section A)
used = collections.Counter(); ntree = 0
for (tx, ty, hm, wm) in sorted(TPOS, key=lambda t: -(np.array([t[0], t[1], 0]) @ DV)):   # far to near
    nm = min(OKT, key=lambda k: abs(np.log(TREES[k]['h'] / hm)) + 0.6 * abs(np.log(TREES[k]['w'] / max(wm, 5))) + 0.25 * used[k]); used[nm] += 1
    hm *= TGROW.get(round(tx + 877, 1), 1.0)
    T_ = TREES[nm]; p = np.array([tx, ty, 0.0]); f = PXFT * hm / T_['h']
    if stamp(T_, X(p @ UV), Y(0.0), f, p @ DV, flip=(ntree % 2 == 1)): ntree += 1
print('trees', ntree)
# people: on the ground in front of the facade, never inside the ruin (outside the ruin's outer face, a few feet out)
prr = np.random.default_rng(11)
STAND = [k for k in PEOP if PEOP[k]['h'] > 5.3 and PEOP[k]['w'] < 3.0 and not any(b in k for b in ('weapon', 'sword', 'football', 'bikini', 'megaphone', 'crazy', 'bench'))]
dmin = float(np.percentile(d[kt == 'ruin'], 0.2))
slots = np.linspace(U0 + 6, U1 - 6, 9)[[0, 2, 3, 5, 7, 8]] + prr.uniform(-3, 3, 6)
for i, su in enumerate(slots):
    nm = STAND[prr.integers(len(STAND))]; T_ = PEOP[nm]
    stamp(T_, X(su), Y(0.0), PXFT, dmin - 4 - prr.uniform(0, 6), flip=bool(prr.integers(2)), tree=False)
print('people')
# ---------------------------------------------------------------- ground: line + her grey texture below, fading out
tx_ = np.asarray(Image.open(HERE + 'ground_texture_v1.png').convert('L')).astype(float)
gh = H - GROUND_Y; th = int(gh * 0.9); tw = int(th * tx_.shape[1] / tx_.shape[0])
t1 = np.asarray(Image.fromarray(tx_.astype(np.uint8)).resize((tw, th), Image.LANCZOS)).astype(float); t1 = 255 - (255 - t1) * float(os.environ.get('GROUND_STRENGTH', '0.4'))   # v6 (Cindi): fainter (was 0.6)
step = int(tw * 0.62); acc = np.zeros((th, W + tw)); ws = np.zeros_like(acc); rr = np.random.default_rng(3)
ramp = np.minimum(1, np.minimum(np.arange(tw) + 1, tw - np.arange(tw)) / ((tw - step) + 1e-9))[None, :]
for x_ in range(-tw // 3, W, step):
    t_ = t1[:, ::-1] if rr.random() < 0.5 else t1; a_, b_ = max(0, x_), min(acc.shape[1], x_ + tw)
    acc[:, a_:b_] += (t_ * ramp)[:, a_ - x_:b_ - x_]; ws[:, a_:b_] += np.broadcast_to(ramp, t_.shape)[:, a_ - x_:b_ - x_]
row = (acc / np.maximum(ws, 1e-6))[:, :W]
fade = np.clip(np.linspace(0, 1, th) / float(os.environ.get('GROUND_FADE', '0.55')), 0, 1)[:, None] ** 0.9   # v6 (Cindi): fades out in the top 55% (was ^1.6 over the whole band)
img[GROUND_Y:GROUND_Y + th] = row[..., None] * (1 - fade[..., None]) + 255 * fade[..., None]
img[GROUND_Y + th:] = 255
gl = int(round(2.2 / 72 * 225.9 * SS))
img[GROUND_Y - gl // 2:GROUND_Y + gl - gl // 2] = 0
# ---------------------------------------------------------------- page + title
out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((PAGE_W, PAGE_H), Image.LANCZOS)
fig = plt.figure(figsize=(17, 11), dpi=PAGE_W / 17); ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(out); ax.axis('off')
ax.text(0.045 * PAGE_W, 0.075 * PAGE_H, TITLE, fontsize=40, fontproperties=fm.FontProperties(fname=HERE + '../fonts/montserrat-500.ttf', size=40), va='center', color='black')
fig.savefig(STEM + '.png', dpi=PAGE_W / 17); fig.savefig(STEM + '.pdf', dpi=PAGE_W / 17); plt.close(fig)
print('saved', STEM)
