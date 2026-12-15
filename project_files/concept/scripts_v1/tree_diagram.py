"""Tree concept diagram v1: straighten trunk, spread roots, add apples, title.
usage: python3 -I tree_v1.py <in.png> <font.ttf> <out.png>
"""
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

src, font_path, out = sys.argv[1:4]
S = 3  # upscale factor
rng = np.random.default_rng(7)

a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
a = a[10:-10, 10:-10]  # drop paper edge
H0, W0 = a.shape[:2]
paper = np.median(a[a.mean(2) > 236].reshape(-1, 3), axis=0)
ink = np.clip(a / paper, 0, 1)
# clean paper noise, keep pale foliage
ink = 1 - np.clip((1 - ink) - 0.015, 0, None) * 1.015
ink = np.clip(ink, 0, 1)

# ---- trace trunk centre (orig coords, cropped) ----
g = ink.mean(2)
cent = {}
c = 186 - 10
for y in range(480 - 10, 150 - 10, -2):
    lo, hi = int(round(c)) - 14, int(round(c)) + 14
    w = np.clip(0.9 - g[y, lo:hi], 0, None)
    if w.sum() > 0:
        c = (w * np.arange(lo, hi)).sum() / w.sum()
    cent[y] = c
ys = np.array(sorted(cent))
cs = np.array([cent[y] for y in ys])
# upper trunk: hand-read centreline (auto trace jumps onto branches here)
manual = {320: 190, 305: 191, 290: 192, 275: 196, 257: 201, 240: 201, 220: 200, 195: 200}
for yk, xk in manual.items():
    pass
lowmask = ys > 320 - 10
my = np.array(sorted(manual)) - 10.0
mx = np.array([manual[k] for k in sorted(manual)]) - 10.0
ys = np.concatenate([my, ys[lowmask]]).astype(float)
cs = np.concatenate([mx, cs[lowmask]])
o = np.argsort(ys); ys, cs = ys[o], cs[o]
ys_f = np.arange(ys.min(), ys.max() + 1)
cs = np.interp(ys_f, ys, cs); ys = ys_f
# smooth
k = np.ones(7) / 7
cs_s = np.convolve(np.pad(cs, 3, mode="edge"), k, mode="valid")
X0 = float(np.median(cs_s[ys > 380]))  # target vertical axis = base of trunk
Y_SPLIT = 195 - 10  # above this the canopy just moves as a block


def shift_at(y):
    """horizontal shift (orig px) to apply to row y"""
    yy = np.clip(y, Y_SPLIT, ys.max())
    return X0 - np.interp(yy, ys, cs_s)


# ---- upscale ----
W, H = W0 * S, H0 * S
big = cv2.resize(ink, (W, H), interpolation=cv2.INTER_LANCZOS4)
big = np.clip(big, 0, 1)

# output canvas: extra room on top for title, sides for roots
TOP = 110 * S
PADX = 60 * S
BOT = 30 * S
CW, CH = W + 2 * PADX, H + TOP + BOT
yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
oy = yy - TOP  # y in big coords
ox = xx - PADX
y0 = oy / S  # orig coords
# 1) row shift (straighten)
d = shift_at(y0[:, 0])[:, None] * S
sx = ox - d
# 2) root spread: below root crown, stretch horizontally around trunk axis
R0 = 478 - 10  # root crown start (orig)
Rend = H0
t = np.clip((y0 - R0) / (Rend - R0), 0, 1)
spread = 1 + 2.0 * t ** 0.6
ax = X0 * S
sx = ax + (sx - ax) / spread
# slight vertical compression of roots so spread reads more lateral
sy = oy
mapx, mapy = sx.astype(np.float32), sy.astype(np.float32)
warped = cv2.remap(big, mapx, mapy, cv2.INTER_CUBIC,
                   borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1))
warped = np.clip(warped, 0, 1)

# ---- apples ----
gw = warped.mean(2)
fol = cv2.GaussianBlur((gw < 0.9).astype(np.float32), (0, 0), 6 * S)
canopy_y_max = TOP + (300 - 10) * S
cand = np.argwhere((fol > 0.68) & (yy < canopy_y_max) & (yy > TOP + 45 * S))
rng.shuffle(cand)
pts = []
MIND = 30 * S
for (py, px) in cand:
    if all((py - qy) ** 2 + (px - qx) ** 2 > MIND ** 2 for qy, qx in pts):
        pts.append((py, px))
    if len(pts) >= 24:
        break

img = warped.copy()
base = np.array([0.64, 0.38, 0.37])   # muted dusty red
hi_c = np.array([0.84, 0.66, 0.62])
lo_c = np.array([0.46, 0.27, 0.29])
for (py, px) in pts:
    r = rng.uniform(5.5, 7.5) * S
    x0_, y0_ = int(px - 2 * r), int(py - 2 * r)
    x1_, y1_ = int(px + 2 * r), int(py + 2 * r)
    Y, X = np.mgrid[y0_:y1_, x0_:x1_].astype(np.float32)
    u = (X - px) / (r * 1.06)
    v = (Y - py) / r
    # apple silhouette: circle with top dimple, slightly narrower bottom
    rad = np.sqrt(u ** 2 + v ** 2)
    ang = np.arctan2(v, u)
    edge = 1 - 0.12 * np.exp(-((ang + np.pi / 2) / 0.35) ** 2) - 0.05 * np.clip(v, 0, 1)
    m = np.clip((edge - rad) / 0.08 + 0.5, 0, 1)
    # shading: light from upper left
    lit = np.clip(0.5 - 0.45 * (u * 0.6 + v * 0.8), 0, 1)
    col = lo_c + (base - lo_c) * np.clip(lit * 1.6, 0, 1)[..., None]
    spec = np.exp(-(((u + 0.38) ** 2 + (v + 0.4) ** 2) / 0.05))
    col = col + (hi_c - col) * (spec * 0.45)[..., None]
    # watercolour grain
    grain = 1 + 0.06 * cv2.GaussianBlur(rng.standard_normal(m.shape).astype(np.float32), (0, 0), 1.2)
    col = np.clip(col * grain[..., None], 0, 1)
    region = img[y0_:y1_, x0_:x1_]
    # let a little foliage texture sit over the fruit
    tex = region ** 0.5
    m3 = m[..., None] * 0.95
    region[:] = region * (1 - m3) + (col * tex) * m3
    # stem
    sy0 = int(py - r * 0.85)
    cv2.line(region, (int(px - x0_), int(sy0 - y0_)),
             (int(px - x0_ + r * 0.18), int(sy0 - y0_ - r * 0.45)),
             (0.42, 0.36, 0.28), max(1, S), cv2.LINE_AA)

# ---- centre canopy horizontally ----
cmask = img.mean(2)[TOP:TOP + 300 * S] < 0.95
cols = np.where(cmask.sum(0) > 3)[0]
dx = int(CW / 2 - (cols.min() + cols.max()) / 2)
img = np.roll(img, dx, axis=1)
if dx > 0: img[:, :dx] = 1
elif dx < 0: img[:, dx:] = 1
# ---- background + title ----
bg = np.array([246, 245, 241], np.float32) / 255  # cool off-white paper
rgb = np.clip(img * bg, 0, 1)
im = Image.fromarray((rgb * 255).round().astype(np.uint8))
dr = ImageDraw.Draw(im)
font = ImageFont.truetype(font_path, 30 * S)
dr.text((34 * S, 34 * S), "The Building as a Tree", font=font, fill=(74, 80, 86))
im.save(out)
print("apples", len(pts), "axis", X0, "size", im.size)
