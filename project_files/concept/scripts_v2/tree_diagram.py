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


big = cv2.resize(a, (W0 * S, H0 * S), interpolation=cv2.INTER_LANCZOS4)
big = np.clip(big, 0, 1)

TOP, BOT = 70 * S, 70 * S
CW, CH = W0 * S, H0 * S + TOP + BOT - 40 * S
yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
oy = yy - TOP
d = shift_at(oy[:, 0] / S)[:, None] * S
mapx = (xx - d).astype(np.float32)
mapy = oy.astype(np.float32)
img = cv2.remap(big, mapx, mapy, cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1))
img = np.clip(img, 0, 1)

# ---- roots: subtle, thin, fading, drawn as a separate ink layer ----
root = np.zeros((CH, CW), np.float32)
bx, by = X0 * S, TOP + BASE_Y * S
trunk_w = 10 * S


def grow(x, y, ang, w, length, depth):
    step = 2.0 * S
    n = int(length / step)
    for i in range(n):
        ang += rng.normal(0, 0.10)
        # keep heading downward-ish
        ang = np.clip(ang, 0.15, np.pi - 0.15)
        nx, ny = x + np.cos(ang) * step, y + np.sin(ang) * step
        ww = w * (1 - i / n) ** 0.9
        cv2.line(root, (int(x * 4), int(y * 4)), (int(nx * 4), int(ny * 4)),
                 float(1.0), max(1, int(round(ww))), cv2.LINE_AA, shift=2)
        x, y = nx, ny
        if depth < 3 and i > 3 and rng.random() < 0.07:
            side = rng.choice([-1, 1])
            grow(x, y, ang + side * rng.uniform(0.35, 0.8), ww * 0.6,
                 length * rng.uniform(0.35, 0.6), depth + 1)


# main roots fanning out from the base
angles = np.linspace(0.28, np.pi - 0.28, 7) + rng.normal(0, 0.06, 7)
for k, ang in enumerate(angles):
    off = (ang - np.pi / 2) / (np.pi / 2) * trunk_w * 0.45
    lateral = abs(ang - np.pi / 2) / (np.pi / 2)
    length = (55 + 35 * lateral + rng.uniform(-8, 8)) * S
    grow(bx + off, by - 1 * S, ang, 2.6 * S * (1 - 0.35 * lateral), length, 0)
# root flare: widen the trunk base slightly
fl = np.array([[bx - trunk_w * 0.95, by + 3 * S], [bx - trunk_w * 0.5, by - 10 * S],
               [bx + trunk_w * 0.5, by - 10 * S], [bx + trunk_w * 0.95, by + 3 * S]], np.int32)
fl_mask = np.zeros_like(root)
cv2.fillPoly(fl_mask, [fl], 1.0, cv2.LINE_AA)
flare = cv2.GaussianBlur(fl_mask, (0, 0), 1.5 * S)

root = cv2.GaussianBlur(root, (0, 0), 0.6 * S)
# fade with depth so they read as faint, underground
fade = np.clip(1 - (yy - by) / (75 * S), 0, 1) ** 0.8
fade[yy < by - 12 * S] = 0
alpha = np.clip(root, 0, 1) * (0.2 + 0.45 * fade)
alpha[yy < by - 12 * S] = 0
alpha = np.maximum(alpha, flare * 0.9)
root_col = np.array([0.50, 0.50, 0.50])  # trunk grey, a bit lighter
# subtle texture
tex = 1 + 0.05 * cv2.GaussianBlur(rng.standard_normal((CH, CW)).astype(np.float32), (0, 0), 1.0)
rc = np.clip(root_col[None, None, :] * tex[..., None], 0, 1)
img = img * (1 - alpha[..., None]) + rc * alpha[..., None]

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
