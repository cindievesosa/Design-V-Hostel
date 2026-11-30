#!/usr/bin/env python3
"""
grade_plate.py - STEP 3: turn the raw plate into the soft "paper" base the collage sits on.

  - floor: blurred so it reads as a concept surface, with soft dappled light patches
  - pastel grade: lifted blacks, lower contrast, slightly desaturated, a touch warm
  - paper grain + very fine vertical lines (the risograph / paper feel of the reference collage)

usage: python3 -I grade_plate.py PLATE_color.png PLATE_mask.png style.json OUT.png [--seed 3]
(mask = the *_mask.png written by shoot_plate.js; any image works if you pass --no-mask)
Strengths come from the "grade" block of style.json (see 04_PALETTE.md).
"""
import argparse, json
import numpy as np
from PIL import Image, ImageFilter

G0 = {"floor_blur": 6, "dapple": 0.10, "dapple_scale": 0.06, "lift": 14, "fade_contrast": 0.88,
      "desaturate": 0.82, "warm": 0.02, "grain": 4.0, "lines": 2.5, "line_period": 4}

def blur(a, r):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("color"); ap.add_argument("mask"); ap.add_argument("style"); ap.add_argument("out")
    ap.add_argument("--no-mask", action="store_true"); ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args()
    G = dict(G0); G.update(json.load(open(a.style)).get("grade", {}))
    rng = np.random.default_rng(a.seed)
    im = Image.open(a.color).convert("RGB"); W, H = im.size
    x = np.asarray(im).astype(np.float32) / 255
    if a.no_mask: floor = np.zeros((H, W), np.float32)
    else:
        m = np.asarray(Image.open(a.mask).convert("RGB").resize((W, H), Image.NEAREST)).astype(np.int32)
        floor = ((m[..., 0] > 200) & (m[..., 1] < 60) & (m[..., 2] < 60)).astype(np.float32)
    floor_soft = blur(floor, 2)

    # floor: blur, then dappled light (soft blobs of brighter / darker, like light through leaves or a skylight)
    if G["floor_blur"] > 0:
        xb = np.asarray(im.filter(ImageFilter.GaussianBlur(G["floor_blur"]))).astype(np.float32) / 255
        x = x * (1 - floor_soft[..., None]) + xb * floor_soft[..., None]
    if G["dapple"] > 0:
        s = max(4, int(W * G["dapple_scale"]))
        n = rng.random((H // s + 2, W // s + 2)).astype(np.float32)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
        n = blur(np.clip((n - 0.45) * 3, 0, 1), s * 0.35)        # soft-edged patches
        x = x * (1 + (G["dapple"] * (n - 0.35))[..., None] * floor_soft[..., None])

    # pastel grade
    lum = x.mean(2, keepdims=True)
    x = lum + (x - lum) * G["desaturate"]
    mid = float(lum.mean())
    x = mid + (x - mid) * G["fade_contrast"]
    x = G["lift"] / 255 + x * (1 - G["lift"] / 255)
    x[..., 0] += G["warm"]; x[..., 2] -= G["warm"]

    # paper grain + fine vertical lines
    grain = rng.normal(0, G["grain"] / 255, (H, W)).astype(np.float32)
    cols = np.arange(W)
    lines = (np.sin(2 * np.pi * cols / G["line_period"]) * 0.5 + rng.normal(0, 0.5, W)) * G["lines"] / 255
    x = x + (grain + lines[None, :].astype(np.float32))[..., None]
    Image.fromarray(np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)).save(a.out)
    print("wrote", a.out)

if __name__ == "__main__":
    main()
