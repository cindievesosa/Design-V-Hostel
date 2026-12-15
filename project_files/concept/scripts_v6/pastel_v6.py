"""v6: pastel pass with more contrast. usage: python3 -I pastel_v4.py <v3.png> <out.png>"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1:3]
S = 3
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
bg = np.array([246, 245, 241], np.float32) / 255
title_rows = 62 * S
t = im[title_rows:]
# 1) lift towards the paper (less contrast, lighter values)
t = bg - (bg - t) * 0.95
# 2) soften saturation, slight hue-preserving pastel
hsv = cv2.cvtColor(t, cv2.COLOR_RGB2HSV)
h, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
fruit = ((h < 40) | (h > 330)) & (sat > 0.25)
fw = cv2.GaussianBlur(fruit.astype(np.float32), (0, 0), 1.0)
# fruit: pastel coral / peach
sat_f = np.minimum(sat, 0.26 + 0.16 * sat)
val_f = 0.55 + 0.45 * val
# everything else (leaves, trunk, roots): soft and light
sat_o = np.minimum(sat * 0.9, 0.36)
val_o = 0.10 + 0.90 * val
hsv[..., 1] = sat_o * (1 - fw) + sat_f * fw
hsv[..., 2] = np.clip(val_o * (1 - fw) + val_f * fw, 0, 1)
t = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
# 3) cool it a touch (her palette is cool-toned)
t = np.clip(t * np.array([0.995, 1.0, 1.012]), 0, 1)
# keep paper exactly the paper colour
paper = np.abs(im[title_rows:] - bg).max(2) < 0.012
t[paper] = bg
im[title_rows:] = t
Image.fromarray((np.clip(im, 0, 1) * 255).round().astype(np.uint8)).save(out)
