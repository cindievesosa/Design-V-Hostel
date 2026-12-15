"""Tree concept diagram v2: fruit tree, straight trunk, subtle drawn roots, title.
usage: python3 -I tree_v2.py <in.png> <font.ttf> <out.png>
"""
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

src, font_path, out = sys.argv[1:4]
S = 3
rng = np.random.default_rng(11)

a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
H0, W0 = a.shape[:2]
BASE_Y = 506  # trunk base (orig px)

# remove the blue ground shadow below the trunk base
yy0, xx0 = np.mgrid[0:H0, 0:W0]
blue = (a[..., 2] - a[..., 0] > 0.01) & (a.mean(2) > 0.7) & (yy0 > 482)
a[blue] = 1
a[yy0 > BASE_Y + 1] = 1
a[(yy0 > 470) & (a.mean(2) > 0.78)] = 1
a = np.clip(a / 1.0, 0, 1)

# trunk centreline below the canopy (orig px)
ys = np.array([395, 400, 420, 440, 460, 480, 500, 506], float)
cs = np.array([274.5, 274.5, 274.5, 275.5, 277.5, 278.5, 278.0, 278.0])
X0 = 276.0


def shift_at(y):
    return X0 - np.interp(np.clip(y, ys.min(), ys.max()), ys, cs)


a8 = (np.clip(a, 0, 1) * 255).astype(np.uint8)
a = cv2.fastNlMeansDenoisingColored(a8, None, 3, 3, 5, 15).astype(np.float32) / 255
big = cv2.resize(a, (W0 * S, H0 * S), interpolation=cv2.INTER_LANCZOS4)
big = np.clip(big, 0, 1)
# v6 clarity: two-pass unsharp mask (fine detail + local contrast)
for sig, amt in ((1.2, 0.95), (4.0, 0.35)):
    blur = cv2.GaussianBlur(big, (0, 0), sig)
    big = np.clip(big + amt * (big - blur), 0, 1)

TOP, BOT = 70 * S, 175 * S
CW, CH = W0 * S, H0 * S + TOP + BOT - 40 * S
yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
oy = yy - TOP
d = shift_at(oy[:, 0] / S)[:, None] * S
mapx = (xx - d).astype(np.float32)
mapy = oy.astype(np.float32)
img = cv2.remap(big, mapx, mapy, cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1))
img = np.clip(img, 0, 1)

# ---- roots v3: detailed, branching, shaded, with fine rootlets ----
body = np.zeros((CH, CW), np.float32)   # root body (dark outline)
core = np.zeros((CH, CW), np.float32)   # lighter core = rounded look
hair = np.zeros((CH, CW), np.float32)   # fine rootlets
bx, by = X0 * S, TOP + BASE_Y * S
trunk_w = 10 * S


def L(img_, p, q, w, v=1.0):
    cv2.line(img_, (int(p[0] * 8), int(p[1] * 8)), (int(q[0] * 8), int(q[1] * 8)),
             float(v), max(1, int(round(w))), cv2.LINE_AA, shift=3)


def rootlets(x, y, ang, n):
    for _ in range(n):
        a2 = ang + rng.uniform(-1.3, 1.3)
        ln = rng.uniform(2, 6) * S
        px, py = x, y
        for j in range(4):
            a2 += rng.normal(0, 0.25)
            qx, qy = px + np.cos(a2) * ln / 4, py + np.sin(a2) * ln / 4
            L(hair, (px, py), (qx, qy), 1, 0.8)
            px, py = qx, qy


def grow(x, y, ang, w, length, depth, wander=0.08):
    step = 1.5 * S
    n = max(3, int(length / step))
    for i in range(n):
        ang += rng.normal(0, wander)
        ang = np.clip(ang, 0.05, np.pi - 0.05)
        nx, ny = x + np.cos(ang) * step, y + np.sin(ang) * step
        ww = max(0.8, w * (1 - i / n) ** 0.8)
        L(body, (x, y), (nx, ny), ww)
        if ww > 2.2:
            L(core, (x - 0.15 * ww, y - 0.1 * ww), (nx - 0.15 * ww, ny - 0.1 * ww), ww * 0.35)
        x, y = nx, ny
        if depth < 5 and i > 2 and rng.random() < 0.11 - 0.012 * depth:
            side = rng.choice([-1, 1])
            grow(x, y, ang + side * rng.uniform(0.3, 0.9), ww * rng.uniform(0.5, 0.7),
                 length * (1 - i / n) * rng.uniform(0.5, 0.85), depth + 1, wander * 1.3)
        if ww < 2.5 and rng.random() < 0.18:
            rootlets(x, y, ang, rng.integers(1, 3))
    rootlets(x, y, ang, rng.integers(3, 7))


# main roots: shallow laterals + diagonal roots + a few sinkers
mains = list(np.linspace(0.10, 0.75, 4)) + list(np.linspace(np.pi - 0.75, np.pi - 0.10, 4)) \
    + [1.15, 1.4, 1.62, 1.85, 2.05]
for ang in mains:
    ang += rng.normal(0, 0.05)
    lateral = abs(ang - np.pi / 2) / (np.pi / 2)
    off = np.cos(ang) * trunk_w * 0.42
    length = (60 + 55 * lateral + rng.uniform(-10, 10)) * S
    w0 = (4.2 - 1.6 * lateral) * S
    # buttress: start inside the trunk base so roots flare out of it
    grow(bx + off * 0.6, by - 6 * S, ang * 0.6 + np.pi / 2 * 0.4, w0 * 1.3, 7 * S, 9)
    grow(bx + off, by, ang, w0, length, 0)

# root flare / crown
fl = np.array([[bx - trunk_w * 1.15, by + 4 * S], [bx - trunk_w * 0.55, by - 12 * S],
               [bx + trunk_w * 0.55, by - 12 * S], [bx + trunk_w * 1.15, by + 4 * S]], np.int32)
fl_mask = np.zeros_like(body)
cv2.fillPoly(fl_mask, [fl], 1.0, cv2.LINE_AA)
flare = cv2.GaussianBlur(fl_mask, (0, 0), 0.8 * S)

body = cv2.GaussianBlur(np.clip(body, 0, 1), (0, 0), 0.35 * S)
core = cv2.GaussianBlur(np.clip(core, 0, 1), (0, 0), 0.5 * S)
hair = cv2.GaussianBlur(np.clip(hair, 0, 1), (0, 0), 0.3 * S)
# bark-like streaky texture
nz = cv2.GaussianBlur(rng.standard_normal((CH, CW)).astype(np.float32), (0, 0), 1.2)
nz = nz / (nz.std() + 1e-6)
# fade with depth so they still read as underground and soft
dist = np.sqrt(((xx - bx) / 1.6) ** 2 + (yy - by) ** 2)
fade = np.clip(1 - dist / (115 * S), 0, 1) ** 0.7
fade[yy < by - 14 * S] = 0
a_body = np.clip(body * (0.22 + 0.5 * fade) * (1 + 0.06 * nz), 0, 1)
a_hair = hair * (0.12 + 0.3 * fade)
a_body[yy < by - 14 * S] = 0
a_hair[yy < by - 14 * S] = 0
alpha = np.maximum(np.maximum(a_body, a_hair), flare * 0.9)
dark = np.array([0.44, 0.44, 0.45])   # trunk grey
light = np.array([0.66, 0.66, 0.66])  # highlight on the rounded roots
mix = np.clip(core * 0.7, 0, 1)[..., None]
rc = dark * (1 - mix) + light * mix
pass  # roots added later in roots_v5.py

# centre the whole tree horizontally
m = img.mean(2) < 0.92
cols = np.where(m.sum(0) > 2)[0]
dx = int(CW / 2 - (cols.min() + cols.max()) / 2)
img = np.roll(img, dx, axis=1)
if dx > 0:
    img[:, :dx] = 1
elif dx < 0:
    img[:, dx:] = 1

bg = np.array([246, 245, 241], np.float32) / 255
rgb = np.clip(img * bg, 0, 1)
im = Image.fromarray((rgb * 255).round().astype(np.uint8))
dr = ImageDraw.Draw(im)
font = ImageFont.truetype(font_path, 26 * S)
dr.text((28 * S, 26 * S), "The Building as a Tree", font=font, fill=(74, 80, 86))
im.save(out)
print(im.size, dx)
