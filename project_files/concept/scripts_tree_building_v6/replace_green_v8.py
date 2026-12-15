"""Tree v8: Photoshop-style Replace Color on the greens only -> muted dark pastel green.
usage: python3 -I replace_green_v8.py tree_v7.png out.png"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)          # H in degrees 0-360
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
# selection: greens (hue 55-170 deg) with feathered edges ("fuzziness"), ignoring near-greys
CEN, HALF, FEATH = 110.0, 52.0, 18.0
dh = np.abs(((h - CEN + 180) % 360) - 180)
w = np.clip((HALF + FEATH - dh) / FEATH, 0, 1) * np.clip((s - 0.06) / 0.08, 0, 1)
w = cv2.GaussianBlur(w, (0, 0), 0.8)
# target: muted dark pastel green (around #6F8A73), keep the leaf shading
TH = 118.0
h2 = TH + (h - CEN) * 0.15                        # compress hue variety toward the target
s2 = np.clip(0.10 + 0.22 * s, 0, 0.21)
v2 = np.clip(v * 0.86, 0, 1)
new = cv2.cvtColor(np.dstack([h2 % 360, s2, v2]).astype(np.float32), cv2.COLOR_HSV2RGB)
res = a * (1 - w[..., None]) + new * w[..., None]
Image.fromarray((np.clip(res, 0, 1) * 255).round().astype(np.uint8)).save(out)
print('selected px', int((w > 0.5).sum()))
