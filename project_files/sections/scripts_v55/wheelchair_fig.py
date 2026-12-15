# v55 (Cindi): an ORIGINAL front-view figure of a woman in a manual wheelchair, waving - same pose idea and line style as her
# reference (white fill, heavier silhouette, light inner lines), drawn from scratch (not traced). Feet, ground at y=0, x centred.
# out: figs/wheelchair_v1.svg (1/8" = 1'-0" style preview, any size) + trees/wheelchair_v1.pkl (same format as people_v1.pkl)
import numpy as np, pickle
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
def cap(pts, w): return LineString(pts).buffer(w / 2, cap_style=1, join_style=1, resolution=10)
def taper(pts, w0, w1):   # limb that narrows from w0 to w1
    pts = np.asarray(pts, float); return unary_union([LineString(pts[i:i + 2]).buffer((w0 + (w1 - w0) * (i + 0.5) / (len(pts) - 1)) / 2, cap_style=1, resolution=10) for i in range(len(pts) - 1)])
def ell(cx, cy, rx, ry, rot=0): return affinity.rotate(affinity.scale(Point(cx, cy).buffer(1, resolution=24), rx, ry), rot, origin=(cx, cy))
def rbox(x0, y0, x1, y1, r): return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, resolution=8)
PARTS = []   # (name, shapely polygon, [detail lines])
def part(nm, g, det=()): PARTS.append((nm, g.buffer(0), [np.asarray(d, float) for d in det]))
# --- wheelchair, back to front
for s in (-1, 1):
    part('push handle', unary_union([cap([(s * 0.74, 2.2), (s * 0.76, 3.15)], 0.07), cap([(s * 0.76, 3.12), (s * 0.84, 3.18)], 0.09)]))
for s in (-1, 1):   # big rear wheels, seen almost edge-on with a little camber
    w = Polygon([(s * 0.96, 0.02), (s * 1.10, 0.02), (s * 1.03, 2.02), (s * 0.92, 2.02)]).buffer(0.05, resolution=8)
    part('wheel', w, [[(s * 0.99, 0.12), (s * 0.94, 1.92)], [(s * 1.06, 0.12), (s * 1.0, 1.92)], [(s * 0.9, 0.35), (s * 0.87, 1.7)], [(s * 0.88, 0.95), (s * 0.95, 0.95)]])
    part('handrim', cap([(s * 0.885, 0.3), (s * 0.86, 1.75)], 0.035))
for s in (-1, 1):
    part('caster', rbox(s * 0.86 - 0.06, 0.0, s * 0.86 + 0.06, 0.44, 0.05), [[(s * 0.86, 0.06), (s * 0.86, 0.38)]])
    part('caster fork', cap([(s * 0.86, 0.42), (s * 0.84, 0.62)], 0.06))
    part('side frame', unary_union([cap([(s * 0.8, 0.6), (s * 0.8, 2.16)], 0.07), cap([(s * 0.8, 0.95), (s * 0.62, 0.3)], 0.06)]))
part('seat', rbox(-0.7, 1.5, 0.7, 1.74, 0.07), [[(-0.62, 1.66), (0.62, 1.66)]])
part('footplate', rbox(-0.58, 0.16, 0.58, 0.26, 0.03))
# --- person
part('torso', Polygon([(-0.52, 1.98), (0.52, 1.98), (0.6, 2.25), (0.58, 2.6), (0.66, 3.1), (0.68, 3.38), (0.55, 3.55), (0.28, 3.62), (-0.28, 3.62), (-0.55, 3.55), (-0.68, 3.38), (-0.66, 3.1), (-0.58, 2.6), (-0.6, 2.25)]).buffer(0.06, resolution=10),
     [[(0.0, 3.5), (0.0, 2.05)], [(-0.16, 3.62), (0.0, 3.38), (0.16, 3.62)], [(-0.24, 3.6), (-0.12, 3.34)], [(0.24, 3.6), (0.12, 3.34)],
      [(-0.55, 2.2), (-0.2, 2.12), (0.2, 2.12), (0.55, 2.2)], [(-0.42, 2.9), (-0.3, 2.5)], [(0.45, 2.95), (0.36, 2.55)]] +
     [[(0.025, y), (0.045, y)] for y in (3.2, 2.85, 2.5)])
part('neck', box(-0.11, 3.5, 0.11, 3.78), [[(-0.08, 3.6), (0.0, 3.55), (0.08, 3.6)]])
hair = Polygon([(-0.37, 3.76), (-0.4, 4.0), (-0.38, 4.28), (-0.26, 4.47), (0.0, 4.54), (0.26, 4.47), (0.38, 4.28), (0.4, 4.0), (0.37, 3.76), (0.27, 3.72), (-0.27, 3.72)]).buffer(0.04, resolution=8)
part('hair back', hair, [[(-0.35, 3.8), (-0.37, 4.1), (-0.3, 4.32)], [(0.35, 3.8), (0.37, 4.1), (0.3, 4.32)]])
part('face', ell(0.0, 4.0, 0.235, 0.31),
     [[(-0.14, 4.06), (-0.06, 4.06)], [(0.06, 4.06), (0.14, 4.06)], [(-0.15, 4.13), (-0.05, 4.15)], [(0.05, 4.15), (0.15, 4.13)],
      [(0.0, 4.03), (-0.02, 3.93), (0.02, 3.92)], [(-0.08, 3.83), (0.0, 3.8), (0.08, 3.83)]])
fringe = Polygon([(-0.33, 3.95), (-0.27, 4.2), (-0.12, 4.3), (0.03, 4.33), (0.06, 4.27), (0.15, 4.29), (0.27, 4.2), (0.33, 3.95), (0.38, 4.15), (0.33, 4.36), (0.15, 4.5), (-0.15, 4.5), (-0.33, 4.36), (-0.38, 4.15)]).buffer(0.015).intersection(hair)
part('hair front', fringe, [[(0.04, 4.5), (0.05, 4.34)], [(-0.12, 4.46), (-0.2, 4.3)], [(0.14, 4.46), (0.22, 4.3)]])
# resting arm (her left = viewer's right): shoulder -> elbow -> hand on the push rim
part('resting upper arm', taper([(0.66, 3.4), (0.78, 2.95), (0.84, 2.6)], 0.3, 0.24), [[(0.64, 2.75), (0.98, 2.7)]])
part('armrest R', rbox(0.6, 2.12, 0.94, 2.3, 0.05))
part('resting forearm', taper([(0.84, 2.62), (0.9, 2.3), (0.93, 2.0)], 0.22, 0.17))
part('resting hand', ell(0.93, 1.86, 0.08, 0.15, 5), [[(0.9, 1.8), (0.9, 1.92)]])
# legs: knees forward (foreshortened thighs), shins down to the footplate
for s in (-1, 1):
    part('knee', ell(s * 0.28, 1.92, 0.27, 0.17), [[(s * 0.1, 1.86), (s * 0.45, 1.86)]])
for s in (-1, 1):
    part('shin', Polygon([(s * 0.06, 1.88), (s * 0.5, 1.88), (s * 0.47, 0.45), (s * 0.14, 0.45)]).buffer(0.02), [[(s * 0.3, 1.8), (s * 0.31, 0.55)]])
    part('shoe', Polygon([(s * 0.12, 0.26), (s * 0.5, 0.26), (s * 0.5, 0.4), (s * 0.44, 0.5), (s * 0.17, 0.5), (s * 0.12, 0.42)]).buffer(0.03), [[(s * 0.2, 0.42), (s * 0.42, 0.42)], [(s * 0.24, 0.38), (s * 0.3, 0.46), (s * 0.36, 0.38)]])
part('armrest L', rbox(-0.94, 2.12, -0.6, 2.3, 0.05))
# waving arm (her right = viewer's left): shoulder -> elbow beside the chest -> forearm up -> open hand
part('waving upper arm', taper([(-0.64, 3.38), (-0.84, 2.95), (-0.92, 2.72)], 0.3, 0.25), [[(-1.06, 2.86), (-0.78, 2.72)], [(-1.05, 2.78), (-0.8, 2.65)]])
part('waving forearm', taper([(-0.92, 2.74), (-0.9, 3.3), (-0.84, 3.88)], 0.23, 0.16))
palm = ell(-0.83, 4.02, 0.12, 0.15, -6)
fingers = [cap([(-0.92 + 0.06 * i, 4.12), (-0.95 + 0.075 * i, 4.37 + (0.04 if i in (1, 2) else 0))], 0.055) for i in range(4)]
thumb = cap([(-0.72, 3.98), (-0.62, 4.12)], 0.06)
part('hand', unary_union([palm, thumb] + fingers), [[(-0.86, 3.95), (-0.8, 4.05)]])
# silhouette + outputs
SIL = unary_union([g for _, g, _ in PARTS]).buffer(0.03).buffer(-0.03)
SIL = unary_union([Polygon(p.exterior) for p in getattr(SIL, 'geoms', [SIL])])   # no pin holes in the silhouette
H_ = SIL.bounds[3]; print('height', round(H_, 2), 'width', round(SIL.bounds[2] - SIL.bounds[0], 2), 'parts', len(PARTS))
def rings(g):
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon': continue
        out.append(np.asarray(p.exterior.coords)); out += [np.asarray(r.coords) for r in p.interiors]
    return out
def sub_of(rs, closed=True):
    return [[('M', tuple(map(float, r[0])))] + [('L', tuple(map(float, q))) for q in r[1:]] + ([('Z',)] if closed else []) for r in rs]
items = [dict(sub=sub_of(rings(SIL)), fill=(1.0, 1.0, 1.0), stroke=None, lw=0.02, evenodd=False)]
for nm, g, det in PARTS:   # back to front: each part covers the lines behind it
    items.append(dict(sub=sub_of(rings(g)), fill=(1.0, 1.0, 1.0), stroke=(0.5, 0.5, 0.5), lw=0.028, evenodd=False))
    if det: items.append(dict(sub=sub_of(det, False), fill=None, stroke=(0.5, 0.5, 0.5), lw=0.024, evenodd=False))
items.append(dict(sub=sub_of(rings(SIL)), fill=None, stroke=(0.0, 0.0, 0.0), lw=0.06, evenodd=False))   # heavier silhouette
x0, _, x1, _ = SIL.bounds
pickle.dump({'woman in wheelchair waving (v55, original)': dict(items=items, h=H_, w=x1 - x0, x0=x0, x1=x1)}, open('trees/wheelchair_v1.pkl', 'wb'))
# SVG (scaled 100 px per ft), same layering
S = 100; Wp = (x1 - x0 + 0.4) * S; Hp = (H_ + 0.3) * S
def d_of(sub): return ' '.join(('M' if s[0] == 'M' else 'L' if s[0] == 'L' else 'Z') + ('' if s[0] == 'Z' else f' {(s[1][0] - x0 + 0.2) * S:.1f} {(H_ + 0.15 - s[1][1]) * S:.1f}') for r in sub for s in r)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wp:.0f}" height="{Hp:.0f}" viewBox="0 0 {Wp:.0f} {Hp:.0f}">']
for it in items:
    fill = 'white' if it['fill'] else 'none'; st = 'none' if it['stroke'] is None else ('#000' if it['stroke'][0] == 0 else '#8E949B')
    svg.append(f'<path d="{d_of(it["sub"])}" fill="{fill}" stroke="{st}" stroke-width="{it["lw"] * S:.2f}" stroke-linejoin="round" stroke-linecap="round"/>')
svg.append('</svg>'); open('figs/wheelchair_v1.svg', 'w').write('\n'.join(svg))
