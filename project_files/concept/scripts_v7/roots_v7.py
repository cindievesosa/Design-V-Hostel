"""v5: composite Cindi's root silhouette under the pastel tree, in root colours.
usage: python3 -I roots_v5.py <pastel_base.png> <roots.png> <out.png> <trunk_x> <trunk_base_y>
"""
import sys
import numpy as np
import cv2
from PIL import Image

base_p, roots_p, out = sys.argv[1:4]
bx, by = float(sys.argv[4]), float(sys.argv[5])

img = np.asarray(Image.open(base_p).convert("RGB")).astype(np.float32) / 255
H, W = img.shape[:2]
r = np.asarray(Image.open(roots_p).convert("L")).astype(np.float32) / 255
# ink alpha (checkerboard bg is 0.90-1.0, roots are near 0)
alpha = np.clip((0.82 - r) / 0.72, 0, 1)

# trunk stub in the silhouette: find its centre and width at the top rows
top = alpha[2:6].mean(0) > 0.5
cols = np.where(top)[0]
stub_cx, stub_w = (cols.min() + cols.max()) / 2, cols.max() - cols.min() + 1

# measure trunk width in the image just above the base
row = img[int(by - 30)].mean(1)
tc = np.where(np.abs(np.arange(W) - bx) < 40)[0]
tc = tc[row[tc] < 0.85]
trunk_w = tc.max() - tc.min() + 1
s = trunk_w * 1.08 / stub_w
rs = cv2.resize(alpha, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
rs = np.clip(rs, 0, 1)
rh, rw = rs.shape
# fade the bottom 18% so the source's cut-off edge doesn't show
fy = np.clip((rh - np.arange(rh)) / (0.18 * rh), 0, 1) ** 1.3
rs = rs * fy[:, None]
x0 = int(round(bx - stub_cx * s))
y0 = int(round(by - 14))  # overlap the trunk base slightly

A = np.zeros((H, W), np.float32)
ys0, ys1 = max(0, y0), min(H, y0 + rh)
xs0, xs1 = max(0, x0), min(W, x0 + rw)
A[ys0:ys1, xs0:xs1] = rs[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]

# root colours: pastel earthy browns, darker near the crown, lighter at tips
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.clip(np.sqrt(((xx - bx) / 1.7) ** 2 + (yy - by) ** 2) / (rh * 0.95), 0, 1)
# v7: bark colour sampled from the trunk (mean of trunk pixels)
tr = img[int(by - 230):int(by - 30), int(bx - 15):int(bx + 16)].reshape(-1, 3)
tr = tr[tr.mean(1) < 0.78]
bark = tr.mean(0)
dark = bark * 0.93
light = bark + (np.array([0.80, 0.80, 0.80]) - bark) * 0.3  # same hue, lighter at tips
col = dark + (light - dark) * (d ** 0.7)[..., None]
# blend trunk grey into root brown over the first few px below the base
trunk_grey = bark
tb = np.clip((yy - by) / 40, 0, 1)[..., None]
col = trunk_grey * (1 - tb) + col * tb
# fine grain
g = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H, W)).astype(np.float32), (0, 0), 1.0)
col = np.clip(col * (1 + 0.07 * g)[..., None], 0, 1)  # bark-like grain
a = A * (0.97 - 0.2 * d)  # tips a bit softer
# let the real trunk texture show through where roots overlap it
a = a * np.clip((yy - (by - 14)) / 16, 0, 1)
out_img = img * (1 - a[..., None]) + col * a[..., None]

# trim empty space at the bottom
rows = np.where((np.abs(out_img - img[5, 5]).max(2) > 0.03).any(1))[0]
bottom = min(H, rows.max() + 60)
out_img = out_img[:bottom]
Image.fromarray((np.clip(out_img, 0, 1) * 255).round().astype(np.uint8)).save(out)
print("scale", round(s, 3), "trunk_w", trunk_w, "size", out_img.shape[1], out_img.shape[0])
