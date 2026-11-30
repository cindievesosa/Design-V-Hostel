#!/usr/bin/env python3
"""
enchant.py - the atmosphere pass (STEP 5 of the pipeline).

Takes the finished collage (plate + photo entourage) and gives it the
"enchanted" presentation look:
  1. crop + upscale to the sheet format (default 17x11 in at 200 dpi = 3400x2200)
  2. warm, slightly lifted grade
  3. soft bloom around every light source (grow lights, lamps, bright windows)
  4. faint diagonal light shafts from the window side
  5. a sparse scatter of floating pollen / dust motes
  6. fade to paper-white in the title corner (top-left by default) + a thin edge veil
  7. a whisper of grain so the added layers sit in the same "paper" as the image

Only Pillow + numpy are needed.

usage:
  python3 -I enchant.py IN.png OUT.png [--style ../palettes/my_project.json]
         [--fade top-left|top-right|none] [--window-side right|left|none]
         [--lights auto | "x0,y0,x1,y1;x0,y0,x1,y1"]  (fractions of the image, 0..1)
         [--size 3400x2200] [--keep 0.4] [--seed 7] [--debug-dir DIR]

--keep is where the crop sits when the source is taller than the sheet:
0 keeps the top, 1 keeps the bottom, 0.48 (default) is what the reference
sheet used (nearly centred).
All strengths come from the palette JSON (see 04_PALETTE.md) so the
same script works for any colour scheme.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageFilter

DEFAULT = {
    "paper": "#FCFCFA",          # what the fade dissolves into (match the slide background)
    "glow": "#FFEBCC",           # light colour of the bloom
    "shaft": "#FFF4DE",          # light colour of the shafts
    "pollen": "#FFF7E3",         # mote colour
    "warmth": 0.012,             # +R / -B grade (0 = neutral, negative = cool)
    "lift": 0,                   # global lift in 0..255 (pastel, never crushed blacks)
    "saturation": 1.03,          # x saturation after grade
    "contrast": 1.06,            # gentle S around the mid-tone
    "glow_strength": 0.30,
    "shaft_strength": 0.07,
    "shaft_count": 5,
    "shaft_angle_deg": 28,       # from vertical, leaning away from the window side
    "pollen_per_mpx": 32,        # motes per megapixel of output
    "fade_rx": 0.42, "fade_ry": 0.40,   # fade ellipse radii as fraction of W, H
    "fade_core": 0.30,           # inside this part of the ellipse the image is fully paper
    "edge_veil": 0.42,           # paper veil on the fade-side edge (0..1)
    "light_zone": 0.62,          # auto light search stops at this fraction of the height
    "grain": 2.6,                # std of monochrome grain, 0..255
}

def hex2rgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def blur(arr, r):
    """Gaussian blur of a float HxW array (0..1) via Pillow, on a downscaled copy for big radii."""
    h, w = arr.shape
    k = max(1, int(r // 12))
    small = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).resize((max(1, w // k), max(1, h // k)), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(r / k))
    return np.asarray(small.resize((w, h), Image.BICUBIC)).astype(np.float32) / 255

def screen(base, layer):  # both 0..1
    return 1 - (1 - base) * (1 - layer)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--style"); ap.add_argument("--fade", default="top-left")
    ap.add_argument("--window-side", default="right"); ap.add_argument("--lights", default="auto")
    ap.add_argument("--size", default="3400x2200"); ap.add_argument("--keep", type=float, default=0.48)
    ap.add_argument("--seed", type=int, default=7); ap.add_argument("--debug-dir")
    a = ap.parse_args()
    S = dict(DEFAULT)
    if a.style:
        js = json.load(open(a.style)); S.update(js.get("atmosphere", {}))
        if "paper" in js.get("roles", {}): S["paper"] = js["roles"]["paper"]
    rng = np.random.default_rng(a.seed)
    W, H = map(int, a.size.lower().split("x"))

    # 1 ---- crop to sheet aspect, upscale, sharpen
    im = Image.open(a.inp).convert("RGB")
    w0, h0 = im.size; target = W / H
    if w0 / h0 < target:            # too tall: crop rows
        ch = round(w0 / target); y = round((h0 - ch) * a.keep); im = im.crop((0, y, w0, y + ch))
    else:                           # too wide: crop columns, centred
        cw = round(h0 * target); x = (w0 - cw) // 2; im = im.crop((x, 0, x + cw, h0))
    up = im.width < W
    im = im.resize((W, H), Image.LANCZOS)
    if up: im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    x = np.asarray(im).astype(np.float32) / 255

    # 2 ---- grade: lift, warmth, gentle contrast, saturation
    lum = x @ np.array([0.299, 0.587, 0.114], np.float32)
    x = x + S["lift"] / 255
    x[..., 0] += S["warmth"] * (0.6 + 0.4 * lum); x[..., 2] -= S["warmth"] * (0.6 + 0.4 * lum)
    x = 0.5 + (x - 0.5) * S["contrast"]
    g = x.mean(2, keepdims=True); x = g + (x - g) * S["saturation"]
    x = np.clip(x, 0, 1)
    lum = x @ np.array([0.299, 0.587, 0.114], np.float32)

    # 3 ---- light sources -> bloom
    if a.lights == "auto":
        sat = x.max(2) - x.min(2)
        # a light fixture = a bright, low-saturation stroke right next to its dark housing.
        # Requiring the dark neighbour stops white walls, stone and sky from glowing.
        bright = (lum > 0.84) & (sat < 0.12)
        near_dark = blur((lum < 0.38).astype(np.float32), W * 0.003) > 0.04
        src = (bright & near_dark).astype(np.float32)
        src[int(H * S["light_zone"]):] = 0         # lights hang in the upper part of a room
        src = (blur(src, W * 0.002) > 0.25).astype(np.float32)   # drop isolated specks
    else:
        src = np.zeros((H, W), np.float32)
        for b in a.lights.split(";"):
            x0, y0, x1, y1 = map(float, b.split(","))
            src[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
    bloom = 0.55 * blur(src, W * 0.012) + 0.45 * blur(src, W * 0.045)
    bloom = np.clip(bloom / max(bloom.max(), 1e-6), 0, 1) ** 0.8
    gc = hex2rgb(S["glow"]) / 255
    x = screen(x, bloom[..., None] * gc * S["glow_strength"])

    # 4 ---- light shafts from the window side
    shafts = np.zeros((H, W), np.float32)
    if a.window_side != "none" and S["shaft_count"] > 0:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ang = np.deg2rad(S["shaft_angle_deg"]) * (1 if a.window_side == "right" else -1)
        # coordinate across the beams (beams run diagonally down, away from the windows)
        u = xx * np.cos(ang) + yy * np.sin(ang)
        span = (u.max() - u.min())
        for i in range(int(S["shaft_count"])):
            c = u.min() + span * (0.35 + 0.55 * rng.random()) if a.window_side == "right" else u.min() + span * (0.1 + 0.55 * rng.random())
            wdt = span * (0.015 + 0.03 * rng.random())
            shafts += np.exp(-((u - c) / wdt) ** 2) * (0.6 + 0.4 * rng.random())
        side = xx / W if a.window_side == "right" else 1 - xx / W
        shafts *= smoothstep(0.15, 0.85, side) * (1 - smoothstep(0.25, 0.95, yy / H))
        shafts = blur(np.clip(shafts, 0, 1), W * 0.01)
    sc = hex2rgb(S["shaft"]) / 255
    x = screen(x, shafts[..., None] * sc * S["shaft_strength"])

    # 5 ---- pollen: sparse motes, denser where there is light, upper 2/3
    n = int(S["pollen_per_mpx"] * W * H / 1e6)
    weight = 0.25 + bloom + 2 * shafts
    weight[int(H * 0.8):] *= 0.15
    p = (weight / weight.sum()).ravel()
    idx = rng.choice(W * H, size=n, p=p, replace=False)
    motes = np.zeros((H, W), np.float32)
    py, px = np.divmod(idx, W)
    r = rng.choice([1, 1, 1, 2, 2, 3], size=n) * (W / 3400)
    alpha = rng.uniform(0.35, 0.95, size=n)
    for yv, xv, rv, av in zip(py, px, r, alpha):
        R = max(1, int(np.ceil(rv * 3)))
        y0, y1, x0, x1 = max(0, yv - R), min(H, yv + R + 1), max(0, xv - R), min(W, xv + R + 1)
        gy, gx = np.mgrid[y0:y1, x0:x1]
        d2 = (gy - yv) ** 2 + (gx - xv) ** 2
        motes[y0:y1, x0:x1] = np.maximum(motes[y0:y1, x0:x1], av * np.exp(-d2 / (2 * (rv * 0.8) ** 2)))
    halo = blur(motes, 6 * W / 3400) * 1.6
    pc = hex2rgb(S["pollen"]) / 255
    x = screen(x, np.clip(motes + halo, 0, 1)[..., None] * pc)

    # 6 ---- fade to paper in the title corner + edge veil
    fade = np.zeros((H, W), np.float32)
    if a.fade != "none":
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cx = 0 if "left" in a.fade else W
        d = np.sqrt(((xx - cx) / (S["fade_rx"] * W)) ** 2 + (yy / (S["fade_ry"] * H)) ** 2)
        fade = 1 - smoothstep(S["fade_core"], 1.0, d)
        # soft veil down the fade-side edge and along the top, so the corner does not read as a blob
        ex = xx / W if "left" in a.fade else 1 - xx / W
        fade = np.maximum(fade, S["edge_veil"] * (1 - smoothstep(0.0, 0.22, ex) ** 0.7))
        fade = np.maximum(fade, 1.4 * S["edge_veil"] * (1 - smoothstep(0.0, 0.22, yy / H)) * (1 - smoothstep(0.0, 0.75, ex)) )
        fade = blur(fade, W * 0.02)
    paper = hex2rgb(S["paper"]) / 255
    x = x * (1 - fade[..., None]) + paper * fade[..., None]

    # 7 ---- grain
    gr = rng.normal(0, S["grain"] / 255, size=(H, W)).astype(np.float32)
    gr = np.asarray(Image.fromarray(np.clip((gr + 0.5) * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255 - 0.5
    x = x + gr[..., None] * (1 - fade[..., None])

    out = Image.fromarray(np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8))
    out.save(a.out, quality=92) if a.out.lower().endswith((".jpg", ".jpeg")) else out.save(a.out)
    if a.debug_dir:
        os.makedirs(a.debug_dir, exist_ok=True)
        for nm, arr in (("bloom", bloom), ("shafts", shafts), ("motes", motes), ("fade", fade), ("light_sources", src)):
            Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).save(os.path.join(a.debug_dir, nm + ".png"))
    print(f"wrote {a.out} {W}x{H}; {n} motes; fade={a.fade}; window side={a.window_side}")

if __name__ == "__main__":
    main()
