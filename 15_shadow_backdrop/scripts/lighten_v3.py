"""v3 = v2 made 25% lighter: every pixel moved 25% of the way to white.

    python lighten_v3.py renders/F5_shadow_v2.png renders/F5_shadow_v3.png [--amount 0.25]

out = in + amount * (1 - in), per sRGB channel (so white stays white, shadows and greys lift evenly).
"""
import argparse, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--amount", type=float, default=0.25); a = ap.parse_args()
x = np.asarray(Image.open(a.src).convert("RGB"), dtype=np.float32) / 255.0
y = x + a.amount * (1.0 - x)
Image.fromarray(np.round(y * 255).astype(np.uint8)).save(a.dst, optimize=True)
print("wrote", a.dst, "min before/after:", x.min(), y.min())
