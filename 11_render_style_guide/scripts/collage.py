#!/usr/bin/env python3
"""
collage.py - STEP 4 (scripted version): layer photo cutouts (people, plants, objects) into the graded plate.

The reference was finished by hand in Photoshop. Use this script when the person wants Claude to do
the layering, or to make a first pass they then refine. It does the things a careful Photoshop user does:
  - scales every cutout from its real height and the camera (no guessing sizes)
  - stands it on the right spot: the cutout's bottom-centre goes on the "foot" pixel you give
  - hides the parts that are behind the model (planter walls in front of plants, a column in front of a person)
  - plants: nothing below the soil line shows, so foliage never spills over the rim or outside the bed
  - matches each cutout to the plate's pastel grade (same desaturation / lift / warmth), then a soft contact shadow
  - pastes far-to-near so nearer things overlap farther things

usage: python3 -I collage.py GRADED.png PLATE_depth.png PLATE_camera.json placements.json style.json OUT.png
placements.json:
[
  {"cutout": "cutouts/woman_straw_hat.png", "foot": [1060, 1520], "height_m": 1.65, "kind": "person"},
  {"cutout": "cutouts/tomato_bush.png", "foot": [1720, 1790], "height_m": 0.9, "kind": "plant", "flip": true},
  ...
]
  foot     = pixel (x, y) in the plate where the cutout touches the ground / the soil surface
  height_m = real height of the thing in the cutout (person 1.55-1.85, child 1.1, lettuce 0.25, tomato 0.9-1.4)
  kind     = person | plant | object   (plant = clipped at the soil line; person/object get a contact shadow)
Cutouts are RGBA PNGs with transparent backgrounds, trimmed or not (the script trims them).
"""
import json, math, sys
import numpy as np
from PIL import Image, ImageFilter

def load_depth(p):
    d = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    return (d[..., 0] / 255 + d[..., 1] / 255 / 255) * 256.0

def tone(rgba, G, strength=1.0):
    """Push a photo cutout into the plate's pastel world (same moves as grade_plate.py, a bit gentler)."""
    a = rgba[..., 3:4]; x = rgba[..., :3]
    lum = x.mean(2, keepdims=True)
    x = lum + (x - lum) * (1 - (1 - G.get("desaturate", 0.82)) * 0.8 * strength)
    lift = G.get("lift", 14) / 255 * 0.8 * strength
    x = lift + x * (1 - lift)
    w = G.get("warm", 0.02) * strength; x[..., 0:1] += w; x[..., 2:3] -= w
    return np.concatenate([np.clip(x, 0, 1), a], 2)

def main():
    graded, depth_p, cam_p, place_p, style_p, out = sys.argv[1:7]
    base = np.asarray(Image.open(graded).convert("RGB")).astype(np.float32) / 255
    H, W = base.shape[:2]
    D = load_depth(depth_p)
    if D.shape != (H, W): D = np.asarray(Image.fromarray(D).resize((W, H), Image.NEAREST))
    cam = json.load(open(cam_p))
    f = (cam["height"] / 2) / math.tan(math.radians(cam["fov"]) / 2) * (H / cam["height"])   # focal length in px
    G = json.load(open(style_p)).get("grade", {})
    items = json.load(open(place_p))
    for it in items: it["_d"] = float(np.median(D[max(0, it["foot"][1] - 2):it["foot"][1] + 3, max(0, it["foot"][0] - 2):it["foot"][0] + 3]))
    items.sort(key=lambda it: -it["_d"])     # far first
    for it in items:
        im = Image.open(it["cutout"]).convert("RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        if bb: im = im.crop(bb)
        if it.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
        d = it["_d"]
        hpx = max(4, int(round(it["height_m"] * f / d)))
        wpx = max(2, int(round(im.width * hpx / im.height)))
        im = im.resize((wpx, hpx), Image.LANCZOS)
        c = np.asarray(im).astype(np.float32) / 255
        c = tone(c, G, it.get("tone", 1.0))
        fx, fy = it["foot"]
        x0, y0 = int(fx - wpx / 2), int(fy - hpx + (hpx * 0.02 if it.get("kind") == "plant" else 0))
        # clip to the image
        cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + wpx), min(H, y0 + hpx)
        if cx0 >= cx1 or cy0 >= cy1: continue
        sub = c[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
        alpha = sub[..., 3].copy()
        # occlusion: hide where the model is clearly in front of this cutout
        tol = max(0.25, 0.04 * d)
        alpha *= (D[cy0:cy1, cx0:cx1] > d - tol)
        if it.get("kind") == "plant":     # roots stay in the soil: nothing below the soil line
            rows = np.arange(cy0, cy1)[:, None]
            alpha *= (rows <= fy)
        if it.get("kind", "person") in ("person", "object"):   # soft contact shadow first, then the cutout over it
            r = max(2.0, wpx * 0.45)
            sx0, sx1 = int(max(0, fx - r * 1.5)), int(min(W, fx + r * 1.5)); sy0, sy1 = int(max(0, fy - r * 0.5)), int(min(H, fy + r * 0.5))
            gy, gx = np.mgrid[sy0:sy1, sx0:sx1]
            sh = np.exp(-(((gx - fx) / r) ** 2 + ((gy - fy) / (r * 0.22)) ** 2)) * 0.22
            base[sy0:sy1, sx0:sx1] *= (1 - sh[..., None])
        a3 = alpha[..., None]
        base[cy0:cy1, cx0:cx1] = base[cy0:cy1, cx0:cx1] * (1 - a3) + sub[..., :3] * a3
    Image.fromarray(np.clip(base * 255 + 0.5, 0, 255).astype(np.uint8)).save(out)
    print(f"wrote {out}: {len(items)} cutouts")

if __name__ == "__main__":
    main()
