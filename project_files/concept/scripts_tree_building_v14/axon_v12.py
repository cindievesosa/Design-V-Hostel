# Exploded axon of the whole hostel (v14 model) for the tree concept diagram.
# usage: python3 axon.py v14.pkl people.pkl out_stem
# layers bottom->top: ruin walls (bark), timber frame + cores (trunk), bridges (branches), units (fruit), PV (leaves)
import sys, os, pickle, json, numpy as np, numba
from PIL import Image
SRC, PEOPLE, STEM = sys.argv[1:4]
AZ = float(os.environ.get('AZ', 225))      # camera azimuth (deg, 0 = from +x)
EL = float(os.environ.get('EL', 32))
OFF = dict(ruin=0.0, frame=float(os.environ.get('O1', 70)), deck=float(os.environ.get('O2', 135)),  # v2: PV rides on the units
           unit=float(os.environ.get('O3', 185)), pv=float(os.environ.get('O4', 240)))
USEP = float(os.environ.get('USEP', 26))   # v3: extra lift per unit floor
OFF['found'] = float(os.environ.get('OF', -45))
OFF.update(u3=OFF['unit'], u4=OFF['unit'] + USEP, u5=OFF['unit'] + 2 * USEP)
W = H = int(os.environ.get('RES', 3200))
O = pickle.load(open(SRC, 'rb'))
UNITC = {'8B': '#DDB7BF', '6B': '#C5D6C6', '4B': '#C2D1DC', 'P-': '#E9E2D5', 'AD': '#E9E2D5', 'SR': '#DCE8DB'}


def classify(o):
    L = o['layer']; last = L.split('::')[-1].lower(); e = np.ptp(o['V'], 0)
    if L.startswith('01'): return 'ruin', '#E4E6E9'
    if L.startswith('02'):
        return ('frame', '#C9B79F') if e[2] > max(e[0], e[1]) else ('frame', '#DDD1BF')
    if L.startswith('03'):
        if 'railing' in last: return None
        return 'frame', '#EEF0F2'
    if L.startswith('14'): return 'found', ('#E6E8EA' if 'piers' in last else '#D9DCDF')   # v10: posts + footings = roots
    if L.startswith('13'): return ('frame', '#C2D1DC') if 'glass' in last else ('frame', '#E8EAEC')
    if L.startswith('07'):
        if min(e[0], e[1]) < 3.0: return None   # v3: drop rail/curb bars (bridges are 5 ft wide)
        return 'deck', '#EEE8DF'
    if L.startswith('08') and last == 'shell':
        code = L.split('::')[-2][:2]
        fl = 'u' + L.split('::')[1][1]
        se = sorted(e)
        if o['col'] == '#dde8f1' or (se[0] < 0.06 and se[1] > 1.5): return 'uglass', '#C2D1DC', fl   # v12: multi-pane glazing objects are glass too                    # v7: glazing panels (glass)
        if se[0] < 0.45 and se[1] < 3.5: return 'uframe', '#B9A487', fl   # v5: wood window/door frames, mullions, doors
        return 'unit', UNITC.get(code, '#E9E2D5'), fl
    if L.startswith('12'): return ('pv', '#8E9DB1') if 'panel' in last else ('pv', '#9AA1A9')
    return None


# v12: units true to the v78 plans: footprints from the plan rectangles (v14 x = plan x - 877), 12 ft tall
PLAN = {'ADA-1':(795.5,-11.45,815.84,-1.45),'ADA-2':(795.5,77.55,815.84,87.55),'P-5':(935.157,77.55,955.5,87.55),'P-6':(935.157,-11.45,955.5,-1.45),'4B-8':(870.25,48.45,880.75,68.55),
 '4B-1':(795.5,39.105,806,59.2),'4B-2':(795.5,15.005,806,35.1),'4B-6':(945,39.305,955.5,59.4),'4B-7':(945,15.005,955.5,35.1),
 'P-1':(795.5,61.883,815.843,71.883),'P-2':(805.157,77.55,825.5,87.55),'P-3':(934.557,61.883,954.9,71.883),'P-4':(934.557,4.05,954.9,14.05),
 '6B-1':(798.05,-11.45,821.46,0.05),'6B-2':(926.0,76.05,949.41,87.55),'SR-1':(814.833,9.55,825.5,30.55),'SR-2':(926.5,-11.45,947.5,-0.783),
 '4B-3':(850.25,47.705,860.75,67.8),'4B-4':(865.45,30.55,885.55,41.05),'4B-5':(888.25,48.455,898.75,68.55),
 '8B-1':(795.5,75.3,819.01,87.55),'8B-2':(795.5,-11.45,819.01,0.8),'8B-3':(931.99,75.3,955.5,87.55),'8B-4':(931.99,-11.45,955.5,0.8),
 'P-7':(795.5,35.55,815.84,45.55),'P-8':(795.5,20.55,815.84,30.55),'P-9':(795.5,5.55,815.84,15.55),
 'P-10':(935.16,60.55,955.5,70.55),'P-11':(935.16,45.55,955.5,55.55),'P-12':(935.16,30.55,955.5,40.55),
 '6B-3':(795.5,48.84,807.0,72.26),'6B-4':(944.0,3.84,955.5,27.26),'SR-3':(825.5,57.88,846.5,68.55),'SR-4':(905.5,57.88,926.5,68.55)}
SHIFT = {'8B-3': np.array([0, 3.25, 0])}    # model has 8B-3 3.25 ft south of the plan
HK = 12.0 / 9.94                             # model shells are 9'-11"; units are 12 ft
def unit_fix(o, V):
    p = o['layer'].split('::'); name = p[2]; base = float(p[1].split('+')[1].split()[0])
    if name in SHIFT: V = V + SHIFT[name]
    x0, y0, x1, y1 = PLAN[name]; c = V.mean(1); e = 0.6
    keep = (c[:, 0] + 877 > x0 - e) & (c[:, 0] + 877 < x1 + e) & (c[:, 1] > y0 - e) & (c[:, 1] < y1 + e)
    V = V[keep]; V[..., 2] = base + (V[..., 2] - base) * HK
    return V
TV, TK, TC, TO = [], [], [], []
for i, o in enumerate(O):
    k = classify(o)
    if k is None: continue
    V = o['V'].astype(np.float64)[o['F']].copy()
    if o['layer'].startswith('08'): V = unit_fix(o, V)
    if k[0] == 'pv':   # PV rides on the 12 ft roof
        c = V.mean(1); m8 = (c[:, 0] + 877 > 931.5) & (c[:, 1] > 71.8) & (c[:, 1] < 85.2); V[m8, :, 1] += 3.25   # PV follows 8B-3
        V[..., 2] += 48 + 9.94 * HK - 57.94
    if len(V) == 0: continue
    if k[0] == 'deck':   # v10: flatten all bridge floors into one clean slab (no lower-level slivers peeking through)
        V[..., 2] = V[..., 2] - np.round(o['V'][:, 2].min() / 12.0) * 12.0 + 36.0
    V[..., 2] += OFF[k[2]] if len(k) > 2 else (OFF['u5'] if k[0] == 'pv' else OFF[k[0]])
    TV.append(V); TK += [k[0]] * len(V); TC += [k[1]] * len(V); TO.append(np.full(len(V), i))
TV = np.concatenate(TV); TK = np.array(TK); TC = np.array(TC); TO = np.concatenate(TO)
N = np.cross(TV[:, 1] - TV[:, 0], TV[:, 2] - TV[:, 0]); A = np.linalg.norm(N, axis=1); ok = A > 1e-10
TV, TK, TC, TO, N = TV[ok], TK[ok], TC[ok], TO[ok], N[ok] / A[ok][:, None]

# view frame
az, el = np.radians(AZ), np.radians(EL)
cam = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)])   # towards camera
D = -cam
R = np.cross(D, [0, 0, 1.0]); R /= np.linalg.norm(R)
U = np.cross(R, D)
N = N * np.where((N @ D) > 0, -1, 1)[:, None]
DP = (N * TV[:, 0]).sum(1)
# facets: merge coplanar same-colour pieces; ruin keeps each stone object
ck = np.unique(TC, return_inverse=True)[1]
key = np.c_[np.full(len(TO), -1), ck, np.round(N * 30).astype(int), np.round(DP * 4).astype(int)]
_, FAC = np.unique(key, axis=0, return_inverse=True); FAC = FAC.reshape(-1).astype(np.int32)
NF = FAC.max() + 1
FK = np.empty(NF, object); FC = np.empty(NF, object); FN = np.zeros((NF, 3))
FK[FAC] = TK; FC[FAC] = TC; FN[FAC] = N

su, sv, sd = TV @ R, TV @ U, TV @ D
pad = 0.04
u0, u1, v0, v1 = su.min(), su.max(), sv.min(), sv.max()
S = min(W * (1 - 2 * pad) / (u1 - u0), H * (1 - 2 * pad) / (v1 - v0))
W = int((u1 - u0) * S / (1 - 2 * pad)); H = int((v1 - v0) * S / (1 - 2 * pad))
ox, oy = W * pad - u0 * S, H * pad + v1 * S
sx, sy = ox + su * S, oy - sv * S
json.dump(dict(R=R.tolist(), U=U.tolist(), S=S, ox=ox, oy=oy, W=W, H=H, OFF=OFF), open(STEM + '_view.json', 'w'))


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


glass = (TC == '#C2D1DC') & (TK != 'unit')
def run(mask):
    zb = np.full((H, W), np.inf); ib = np.full((H, W), -1, np.int32)
    raster(sx[mask], sy[mask], sd[mask], FAC[mask], zb, ib); return zb, ib
ZO, IO = run(~glass); ZG, IG = run(glass); IG[ZG >= ZO] = -1
# v10: drop thin stray bars on the bridge layer (morphological opening of the deck mask)
import cv2 as _cv
dk = ((IO >= 0) & (FK[np.maximum(IO, 0)] == 'deck')).astype(np.uint8)
op = _cv.morphologyEx(dk, _cv.MORPH_OPEN, np.ones((int(os.environ.get('BARK', 11)),) * 2, np.uint8))
thin = (dk > 0) & (op == 0)
IO[thin] = -1; ZO[thin] = np.inf
print('rendered', W, H)


def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
FCOL = np.array([rgb(c) for c in FC])
light = np.array([-0.35, -0.55, 0.76]); light /= np.linalg.norm(light)
shade = 0.80 + 0.20 * np.clip(FN @ light, 0, 1)
shade = np.where(np.abs(FN[:, 2]) > 0.95, 1.0, shade)          # tops stay full colour
img = np.full((H, W, 3), 255.0); alpha = np.zeros((H, W))
m = IO >= 0
img[m] = FCOL[IO[m]] * shade[IO[m]][:, None]; alpha[m] = 1
# v2: ruin = clean planes: snap normals to the 5 main directions, clean speckle with a median, shade per direction
import cv2
AXES = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1.0]])
lab = np.full((H, W), 255, np.uint8)
rm = m & (FK[np.maximum(IO, 0)] == 'ruin')
nn = FN[IO[rm]]; nn = nn * np.where(nn[:, 2:3] < -0.5, -1, 1)
lab[rm] = np.argmax(nn @ AXES.T, 1).astype(np.uint8)
lab = cv2.medianBlur(lab, 7); lab = cv2.medianBlur(lab, 7)
ash = 0.80 + 0.20 * np.clip(AXES @ light, 0, 1); ash[4] = 1.0
ok_ = rm & (lab < 5)
img[ok_] = rgb('#E4E6E9') * ash[lab[ok_]][:, None]
RUINLAB = lab; RUINM = rm
yy, xx = np.nonzero(m)
fk = FK[IO[m]]
# speckle grain on timber + stone
rng = np.random.default_rng(3)
for kd, rate, cols in (('frame', 0.01, ['#B5A386', '#F3EEE6']),):
    sel = np.nonzero(fk == kd)[0]; n = int(len(sel) * rate)
    s = rng.choice(sel, n, replace=False); cc = np.array([rgb(c) for c in cols])[rng.integers(0, len(cols), n)]
    img[yy[s], xx[s]] = img[yy[s], xx[s]] * 0.4 + cc * 0.6
# v3: real unit skin: corrugated polycarbonate ribs on walls, CLT (sandstone) top edge band, lighter roof
Dv = D
wx = (xx + 0.5 - ox) / S; wy = (oy - (yy + 0.5)) / S
Pw = wx[:, None] * R[None] + wy[:, None] * U[None] + ZO[yy, xx][:, None] * Dv[None]
fnu = FN[IO[m]]
un = (fk == 'unit')
wall = un & (np.abs(fnu[:, 2]) < 0.3)
tng = np.cross(np.array([0, 0, 1.0]), fnu[wall]); tng /= np.maximum(np.linalg.norm(tng, axis=1), 1e-9)[:, None]
# v5: translucent tinted polycarbonate over the CLT box: tint + sandstone glow, soft waves with light crests
base = img[yy[wall], xx[wall]]
base = base * 0.55 + rgb('#C9B79F') * shade[IO[m]][wall][:, None] * 0.22 + 255 * 0.23
ph = ((Pw[wall] * tng).sum(1) / 0.45) % 1.0
wave = 1 + 0.06 * np.sin(2 * np.pi * ph)
crest = np.where(np.abs(ph - 0.25) < 0.06, 1.06, 1.0)
trough = np.where(np.abs(ph - 0.75) < 0.05, 0.9, 1.0)
img[yy[wall], xx[wall]] = np.clip(base * (wave * crest * trough)[:, None], 0, 255)
# CLT roof panel with board lines every 2 ft
roof = un & (fnu[:, 2] > 0.9)
bl = ((Pw[roof][:, 0] / 2.0) % 1.0) < 0.05
img[yy[roof], xx[roof]] = rgb('#D9CBB4')
img[yy[roof][bl], xx[roof][bl]] = rgb('#C2B096')
# PV: dark panels with a light cell grid
pvm = (fk == 'pv') & np.array([FC[i] == '#8E9DB1' for i in IO[m]])
npv = fnu[pvm]
t1 = np.cross(np.array([0, 0, 1.0]), npv); t1 /= np.maximum(np.linalg.norm(t1, axis=1), 1e-9)[:, None]
t2 = np.cross(npv, t1)
g1 = (((Pw[pvm] * t1).sum(1) / 0.55) % 1.0) < 0.12
g2 = (((Pw[pvm] * t2).sum(1) / 0.55) % 1.0) < 0.12
gl = g1 | g2
img[yy[pvm][gl], xx[pvm][gl]] = rgb('#E3E8EE')
gm = IG >= 0
img[gm] = img[gm] * 0.5 + rgb('#C2D1DC') * 0.5; alpha[gm] = 1
# lines from facet ids
I = IO; Z = ZO
ln = np.zeros((H, W))
for a, b in (((slice(None), slice(1, None)), (slice(None), slice(None, -1))),
             ((slice(1, None), slice(None)), (slice(None, -1), slice(None)))):
    ia, ib_ = I[a], I[b]; diff = ia != ib_
    bg = (ia < 0) | (ib_ < 0)
    both_ruin = (~bg) & (FK[np.maximum(ia, 0)] == 'ruin') & (FK[np.maximum(ib_, 0)] == 'ruin')
    jump = np.abs(np.where(bg, 1e9, Z[a] - Z[b])) > 1.5
    crease = diff & ~both_ruin
    # v2: ruin keeps outlines + true corners only (no stone joints inside)
    ncos = np.abs((FN[np.maximum(ia, 0)] * FN[np.maximum(ib_, 0)]).sum(-1))
    la, lb = RUINLAB[a], RUINLAB[b]
    corner = both_ruin & (la != lb) & (la < 5) & (lb < 5)
    w = np.where(diff & (bg | jump), 1.0, np.where(corner, 0.6, np.where(crease, 0.7, 0)))
    ln[a] = np.maximum(ln[a], w); ln[b] = np.maximum(ln[b], w)
# drop short line fragments inside the ruin (stone joints)
rl = ((ln > 0) & RUINM).astype(np.uint8)
n_, cc, st, _ = cv2.connectedComponentsWithStats(rl, connectivity=8)
small = np.zeros(n_, bool); small[1:] = np.maximum(st[1:, 2], st[1:, 3]) < 28
kill = small[cc] & (ln < 1.0)
ln[kill] = 0
LC = rgb('#4A5058')
# v9: thinner, lighter lines on the timber frame (columns + beams)
tim = np.zeros((H, W), bool)
fi = np.maximum(IO, 0)
tim = (IO >= 0) & np.isin(FC[fi], ['#C9B79F', '#DDD1BF']) & (FK[fi] == 'frame')
# keep only the line pixel on the timber side's outer half: drop lines where the neighbour above/left is also timber line
ln = np.where(tim, ln * 0.38, ln)
k = ln[..., None] * 0.85
img = img * (1 - k) + LC * k
alpha = np.maximum(alpha, ln * 0.85)
np.save(STEM + '_depth.npy', np.where(np.isinf(ZO), 1e9, ZO).astype(np.float32))
out = np.dstack([np.clip(img, 0, 255), alpha * 255]).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(STEM + '.png')
print('saved', STEM + '.png')
# anchors for the concept diagram: a visible pixel on the left side of each layer, + deck-top spots for people
anc = {}
for kd in ('found', 'ruin', 'frame', 'deck', 'unit', 'pv'):
    sel = np.nonzero(fk == kd)[0]
    if kd == 'frame':   # prefer columns (sandstone)
        sel = sel[np.array([FC[i] == '#C9B79F' for i in IO[m][sel]])]
    px_, py_ = xx[sel], yy[sel]
    lim = np.percentile(px_, 12)
    s2 = px_ <= lim
    j = np.argsort(py_[s2])[len(py_[s2]) // 2]
    anc[kd] = [int(px_[s2][j]), int(py_[s2][j])]
up = (fk == 'deck') & (FN[IO[m]][:, 2] > 0.9)
cand = np.c_[xx[up], yy[up]]
rng2 = np.random.default_rng(int(os.environ.get('PSEED', 4)))
rng2.shuffle(cand)
spots = []
for p in cand:
    # need deck under the whole figure footprint (5 px either side)
    x_, y_ = p
    if all(abs(x_ - q[0]) > 120 or abs(y_ - q[1]) > 60 for q in spots):
        ok_ = all(0 <= x_ + dx < W and IO[y_, x_ + dx] >= 0 and FK[IO[y_, x_ + dx]] == 'deck' for dx in (-12, 0, 12))
        if ok_: spots.append([int(x_), int(y_)])
    if len(spots) >= 14: break
v = json.load(open(STEM + '_view.json')); v['anchors'] = anc; v['people_spots'] = spots
cols_ = [o['V'].mean(0)[:2].tolist() for o in O if o['layer'].startswith('02') and np.ptp(o['V'][:, 2]) > max(np.ptp(o['V'][:, 0]), np.ptp(o['V'][:, 1]))]
v['columns'] = cols_
json.dump(v, open(STEM + '_view.json', 'w'))
print('anchors', anc, 'spots', len(spots))
# v4: per-pixel layer map for orthogonal link routing (0 none, 1 ruin, 2 frame, 3 deck, 4 unit, 5 pv)
KC = {'found': 6, 'ruin': 1, 'frame': 2, 'deck': 3, 'unit': 4, 'uframe': 4, 'uglass': 4, 'pv': 5}
km = np.zeros((H, W), np.uint8)
km[m] = np.array([KC[k_] for k_ in FK[IO[m]]], np.uint8)
np.save(STEM + '_kind.npy', km)
