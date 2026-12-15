import sys, json
import numpy as np
from PIL import Image, ImageFilter
bg = Image.open('/tmp/work/midimg/p-000.png').convert('RGB')
bl = Image.open('/tmp/axo/cover_bld_cool.png').convert('RGB'); mk = Image.open('/tmp/axo/cover_bld_cool_mask.png').convert('L')
Z = np.load('/tmp/axo/cover_bld_cool_z.npy'); cam = json.load(open('/tmp/axo/cover_bld_cool_cam.json'))
x0, x1, y0, y1 = 445, 2959, 498, 1938
L, R, B = [float(v) for v in sys.argv[1:4]]; OUT = sys.argv[4]
s = (R - L) / (x1 - x0)
bc = bl.crop((x0, y0, x1 + 1, y1 + 1)); mc = mk.crop((x0, y0, x1 + 1, y1 + 1))
w, h = int(bc.width * s), int(bc.height * s); top = int(B - h); Li = int(L)
bc = bc.resize((w, h), Image.LANCZOS); mc = mc.resize((w, h), Image.LANCZOS)
A = np.asarray(bg).astype(float); old = A.copy(); Hc, Wc, _ = A.shape
newm = np.zeros((Hc, Wc)); newm[top:top + h, Li:Li + w] = np.asarray(mc) / 255.0
# 1) knock out the old building only: its silhouette (pink stone / roofs / dark lines), filled row by row from just left of it
oy0, oy1, ox0, ox1 = 1100, 1905, 1480, 2985
reg = A[oy0:oy1, ox0:ox1]; r_, g_, b2 = reg[..., 0], reg[..., 1], reg[..., 2]
bm = ((r_ - b2) > 2) | (reg.mean(2) < 150) | (((g_ - b2) > 4) & (reg.mean(2) < 205)) | ((b2 - r_ > 25) & (b2 > 150) & (reg.mean(2) < 190))
bm = np.asarray(Image.fromarray((bm * 255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(5))) > 128
span = np.zeros_like(bm)
for rr in range(bm.shape[0]):
    xs_ = np.nonzero(bm[rr])[0]
    if len(xs_) > 40: span[rr, xs_[0]:xs_[-1] + 1] = True
hole = np.zeros((Hc, Wc), bool); hole[oy0:oy1, ox0:ox1] = span
hole[:, 2600:] = False
hole[1320:1685, 2600:2950] = True   # old building only, keep original ground/trees right of the new ruin
hole[1765:, :] = False
hole &= newm < 0.98
rng = np.random.default_rng(2)
for rr in np.nonzero(hole.any(1))[0]:
    xs_ = np.nonzero(hole[rr])[0]; xl = xs_[0]
    src = old[rr, max(xl - 220, 0):max(xl - 8, 1)]
    if len(src) == 0: continue
    sv = src[rng.integers(0, len(src), len(xs_))]
    water = (sv[:, 2] - sv[:, 0] > 6) & (sv.mean(1) < 220)
    plaza = np.array([214, 224, 215]) + rng.normal(0, 1.5, (len(xs_), 3))
    A[rr, xs_] = np.where(water[:, None], sv, plaza)
sm = np.asarray(Image.fromarray(A.astype('uint8')).filter(ImageFilter.GaussianBlur(1.5))).astype(float)
A[hole] = sm[hole]
fe = np.asarray(Image.fromarray((hole * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(6))).astype(float)[..., None] / 255
A = old * (1 - fe) + A * fe
A = np.where(hole[..., None], np.where(newm[..., None] > 0, A, A), A)
# 2) new building
nb = np.asarray(bc).astype(float); na = (np.asarray(mc).astype(float) / 255)[..., None]
A[top:top + h, Li:Li + w] = A[top:top + h, Li:Li + w] * (1 - na) + nb * na
# 3) her midterm pine, placed at every model tree (layer 09), depth-tested against the new building
sp = old[1175:1352, 1730:1980]
g, b_, r = sp[..., 1], sp[..., 2], sp[..., 0]
al = np.clip(((g - b_) - 2) / 8, 0, 1); al = np.maximum(al, np.clip(((r - b_) - 8) / 12, 0, 1))
al = np.asarray(Image.fromarray((al * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.6))).astype(float) / 255
last = np.nonzero(al[-3:].max(0) > 0.5)[0]; tx_ = float(np.median(last)) if len(last) else sp.shape[1] / 2
SPH, SPW = sp.shape[:2]
pxs = cam['pxft'] * s; vvz = cam['vvz']; dvz = cam['dvz']
TR = sorted(cam['trees'], key=lambda t: -t[2])
for (rx, ry, d0, hm) in TR:
    cx = L + (rx - x0) * s; cy = top + (ry - y0) * s
    Hpx = hm * pxs * vvz * 0.9
    sc = (0.62 * Hpx) / SPH
    tw, th = max(int(SPW * sc), 4), max(int(SPH * sc), 4)
    spr = np.asarray(Image.fromarray(sp.astype('uint8')).resize((tw, th), Image.LANCZOS)).astype(float)
    sa = np.asarray(Image.fromarray((al * 255).astype('uint8')).resize((tw, th), Image.LANCZOS)).astype(float) / 255
    sx0 = int(cx - tx_ * sc); sy0 = int(cy - Hpx)
    # trunk from the sprite bottom to the ground
    trw = max(int(Hpx * 0.012), 2); ty0 = sy0 + th - 2
    layer = np.zeros((Hc, Wc, 4))
    xa, xb = int(cx - trw / 2), int(cx + trw / 2) + 1
    if ty0 < cy: layer[max(ty0, 0):int(cy), max(xa, 0):min(xb, Wc), :3] = [122, 100, 82]; layer[max(ty0, 0):int(cy), max(xa, 0):min(xb, Wc), 3] = 1
    ya, yb = max(sy0, 0), min(sy0 + th, Hc); xa2, xb2 = max(sx0, 0), min(sx0 + tw, Wc)
    if yb > ya and xb2 > xa2:
        ss_ = (slice(ya - sy0, yb - sy0), slice(xa2 - sx0, xb2 - sx0))
        a2 = sa[ss_]; cur = layer[ya:yb, xa2:xb2]
        cur[..., :3] = np.where(a2[..., None] > cur[..., 3:4], spr[ss_], cur[..., :3]); cur[..., 3] = np.maximum(cur[..., 3], a2)
    # depth test: tree point depth = base depth + dvz * height
    ys, xs = np.nonzero(layer[..., 3] > 0.02)
    if len(ys) == 0: continue
    hz = (cy - ys) / (pxs * vvz)
    td = d0 + dvz * hz
    rxp = ((xs - L) / s + x0).astype(int); ryp = ((ys - top) / s + y0).astype(int)
    inside = (rxp >= 0) & (rxp < Z.shape[1]) & (ryp >= 0) & (ryp < Z.shape[0])
    sd = np.full(len(ys), 1e9); sd[inside] = Z[ryp[inside], rxp[inside]]
    vis = td < sd + 0.5
    a = layer[ys, xs, 3] * vis
    A[ys, xs] = A[ys, xs] * (1 - a[:, None]) + layer[ys, xs, :3] * a[:, None]
Image.fromarray(np.clip(A, 0, 255).astype('uint8')).save(OUT)
print('trees', len(TR))
