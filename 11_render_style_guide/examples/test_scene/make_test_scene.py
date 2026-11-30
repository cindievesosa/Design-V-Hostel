#!/usr/bin/env python3
"""Builds a small test hall (model.glb) so you can check the pipeline before using a real model.
usage: python3 -I make_test_scene.py [out.glb]   (needs trimesh, numpy)
Node names carry the role keywords that style.json maps to palette roles."""
import sys, numpy as np, trimesh
S = trimesh.Scene()
def box(name, x0, y0, z0, x1, y1, z1):   # Y-up metres: x across, y up, z along the hall (negative = away)
    b = trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0])
    b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    n = f"{name} {len(S.geometry)}"          # names must be unique or trimesh overwrites the previous part
    S.add_geometry(b, node_name=n, geom_name=n)
L, Wd, Hh = 28.0, 12.0, 5.2
box("FLOOR slab", -1, -0.2, -L, Wd + 1, 0, 1)
box("CEILING", -1, Hh, -L, Wd + 1, Hh + 0.2, 1)
box("ACCENT back wall", -1, 0, -L - 0.3, Wd + 1, Hh, -L)
box("WHITE partition west", -0.3, 0, -L, 0, Hh, 1)
# east masonry wall with three tall openings, set 0.45 m off the timber frame
x = Wd + 0.45
edges = [1.0, -4, -8, -11, -15, -18, -22, -L]
for i in range(len(edges) - 1):
    a, b = edges[i], edges[i + 1]
    if i % 2 == 0: box("MASONRY east pier", x, 0, b, x + 0.6, Hh, a)
    else:
        box("MASONRY east sill", x, 0, b, x + 0.6, 0.9, a)
        box("MASONRY east head", x, 4.3, b, x + 0.6, Hh, a)
        box("GLASS east window", x + 0.3, 0.9, b, x + 0.32, 4.3, a)
# timber frame: columns on a 6 m grid, beams across and along
for zc in np.arange(-2, -L, -6.0):
    for xc in (0.6, Wd - 0.2):
        box("TIMBER column", xc - 0.2, 0, zc - 0.2, xc + 0.2, Hh, zc + 0.2)
    box("TIMBER beam", 0.4, Hh - 0.6, zc - 0.2, Wd, Hh, zc + 0.2)
for xc in (0.6, Wd - 0.2):
    box("TIMBER beam long", xc - 0.2, Hh - 0.6, -L, xc + 0.2, Hh, 0.5)
# planters: two rows of raised beds with soil set 0.08 m below the rim
for zc in np.arange(-3, -24, -5.0):
    for (x0, x1) in ((1.5, 4.5), (6.5, 10.5)):
        # four walls, open top: a solid box would put a lid over the soil
        t = 0.08
        box("PLANTER wall", x0, 0, zc - 2.0, x1, 0.75, zc - 2.0 + t)
        box("PLANTER wall", x0, 0, zc - t, x1, 0.75, zc)
        box("PLANTER wall", x0, 0, zc - 2.0, x0 + t, 0.75, zc)
        box("PLANTER wall", x1 - t, 0, zc - 2.0, x1, 0.75, zc)
        box("SOIL bed", x0 + 0.08, 0.6, zc - 1.92, x1 - 0.08, 0.67, zc - 0.08)
# hanging linear lights over each bed
for zc in np.arange(-4, -24, -5.0):
    for xm in (3.0, 8.5):
        box("LIGHT housing", xm - 0.08, 3.05, zc - 1.2, xm + 0.08, 3.13, zc + 1.2)
        box("LIGHT lens", xm - 0.07, 3.03, zc - 1.18, xm + 0.07, 3.05, zc + 1.18)
        box("LIGHT cable", xm - 0.005, 3.13, zc - 0.005, xm + 0.005, Hh, zc + 0.005)
out = sys.argv[1] if len(sys.argv) > 1 else "model.glb"
S.export(out); print("wrote", out)
