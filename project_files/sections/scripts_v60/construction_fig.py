# v59 (Cindi 08:51): original side-elevation drawings, in feet, of
#   1) a day-cab tractor + flatbed trailer carrying a blue 4-bed unit (20.1 x 10 ft, Frost Blue, corrugated)
#   2) a crawler crane lifting a pink private unit (20.3 x 10 ft)
# Drawn from scratch from simple geometry (her images were only a type reference: not traced).
# v2 (09:00): units drawn as CLT boxes with wood visible (slab edges, end walls, door frame) -> trees/construction_v2.pkl, *_v2.svg
# Output: trees/construction_v1.pkl (items for vec.py) + figs/Truck_v1.svg + figs/Crawler_Crane_v1.svg
# Item = dict(kind='poly'|'line', xy=[(x, z)...] in ft (z up), fc, role: 'sil' (heavy outline) | 'in' (inside line) | 'corr' (corrugation))
import math, pickle, numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

def rbox(x0, z0, x1, z1, r):
    return box(x0 + r, z0 + r, x1 - r, z1 - r).buffer(r, quad_segs=6) if r > 0 else box(x0, z0, x1, z1)
def circ(x, z, r): return Point(x, z).buffer(r, quad_segs=16)
def P(coords): return Polygon(coords)

class Fig:
    def __init__(s): s.items = []; s.parts = []
    def part(s, g, fc='white', outline=True):      # filled part; outline drawn as an inside line, the union gets the silhouette
        for p in getattr(g, 'geoms', [g]):
            s.items.append(dict(kind='poly', xy=list(p.exterior.coords), fc=fc, role=None))
            if outline: s.items.append(dict(kind='line', xy=list(p.exterior.coords), role='in'))
        s.parts.append(g)
    def line(s, pts, role='in'): s.items.append(dict(kind='line', xy=[tuple(p) for p in pts], role=role))
    def ring(s, g, role='in'):
        for p in getattr(g, 'geoms', [g]): s.line(p.exterior.coords, role)
    def finish(s):
        u = unary_union(s.parts)
        for p in getattr(u, 'geoms', [u]): s.items.append(dict(kind='line', xy=list(p.exterior.coords), role='sil'))
        return s.items

def unit(f, x0, z0, L, Hh, fc, door_left=True, seed=3):
    """v2 (Cindi 09:00: accurate, wood visible): CLT box (8 in floor + roof slabs, 5 in end walls, Sandstone wood with grain)
    wrapped in tinted corrugated polycarbonate on the long side; wood-framed door + glazed panel cut through the skin."""
    WD, WL = '#C9B79F', '#DDD1BF'; t = 0.67; e = 0.42
    rng = np.random.default_rng(seed)
    f.part(box(x0, z0, x0 + L, z0 + Hh), fc)                                         # skin
    x = x0 + e + 0.45
    dx = (x0 + 1.4, x0 + 4.6) if door_left else (x0 + L - 4.6, x0 + L - 1.4)        # door + glazed panel opening
    while x < x0 + L - e - 0.2:
        if not (dx[0] - 0.15 < x < dx[1] + 0.15): f.line([(x, z0 + t), (x, z0 + Hh - t)], 'corr')
        x += 0.45
    for zz0, zz1 in ((z0, z0 + t), (z0 + Hh - t, z0 + Hh)): f.part(box(x0, zz0, x0 + L, zz1), WL)   # floor + roof CLT edges
    for xx0, xx1 in ((x0, x0 + e), (x0 + L - e, x0 + L)): f.part(box(xx0, z0 + t, xx1, z0 + Hh - t), WD)   # CLT end walls
    for zz in (z0 + t / 2, z0 + Hh - t / 2):                                         # CLT lamella lines on the slab edges
        f.line([(x0 + 0.2, zz), (x0 + L - 0.2, zz)], 'corr')
    f.part(box(dx[0], z0 + t, dx[1], z0 + Hh - t), WD)                               # wood frame/reveal
    f.part(box(dx[0] + 0.25, z0 + t, dx[0] + 1.45, z0 + 7.4), WL)                    # timber door
    f.line([(dx[0] + 1.2, z0 + 3.6), (dx[0] + 1.2, z0 + 4.2)])
    f.part(box(dx[0] + 1.7, z0 + t + 1.0, dx[1] - 0.25, z0 + Hh - t - 0.25), '#E3EAEF')   # glazed panel
    f.line([(dx[0] + 1.7, z0 + t + 1.0 + 0.4), (dx[1] - 0.25, z0 + t + 1.0 + 0.4)])
    for _ in range(int(L * 2.2)):                                                    # wood speckle on the slab edges
        xx = x0 + rng.uniform(0.2, L - 0.2); zz = (z0 if rng.random() < 0.5 else z0 + Hh - t) + rng.uniform(0.12, t - 0.12)
        f.items.append(dict(kind='poly', xy=list(Point(xx, zz).buffer(0.05, quad_segs=3).exterior.coords), fc='#9E8865', role=None))

# ------------------------------------------------------------------ truck (rear of trailer at x=0, ground z=0, cab to the right)
def truck():
    f = Fig(); FB = '#C2D1DC'
    def wheel(x, r=1.65):
        f.part(circ(x, r, r), 'white'); f.ring(circ(x, r, r * 0.62)); f.ring(circ(x, r, r * 0.22))
        for k in range(8):
            a = k * math.pi / 4; f.ring(circ(x + 0.4 * r * math.cos(a), r + 0.4 * r * math.sin(a), 0.06))
    # trailer: deck, beam, landing gear, tandem axle
    f.part(P([(0.0, 4.3), (22.0, 4.3), (22.0, 5.0), (0.0, 5.0)]))
    f.part(P([(0.8, 3.6), (21.5, 3.6), (21.5, 4.3), (0.8, 4.3)]))
    for x in (1.2, 4.0, 7.0, 10.0, 13.0, 16.0, 19.0): f.line([(x, 4.3), (x, 5.0)])
    f.part(rbox(2.0, 2.9, 9.2, 3.6, 0.15))                                  # suspension box
    f.part(box(14.6, 0.55, 15.0, 3.6)); f.part(rbox(14.1, 0.2, 15.5, 0.55, 0.1))   # landing gear
    f.line([(15.0, 2.2), (15.5, 2.2), (15.5, 1.6)])
    f.part(rbox(0.25, 2.0, 0.7, 3.6, 0.1))                                  # rear bumper post
    wheel(3.6); wheel(7.6)
    # unit + straps
    unit(f, 1.0, 5.0, 20.1, 10.0, FB, door_left=False)
    # tractor (day cab, conventional hood)
    f.part(P([(17.4, 2.8), (33.0, 2.8), (33.0, 3.6), (17.4, 3.6)]))        # frame rail
    f.part(rbox(18.7, 3.6, 22.1, 4.25, 0.1))                                # fifth wheel
    f.part(P([(23.6, 3.6), (28.0, 3.6), (28.0, 10.6), (27.6, 11.2), (24.0, 11.2), (23.6, 10.8)]))   # cab
    f.part(P([(24.4, 7.4), (27.3, 7.4), (27.3, 10.3), (24.9, 10.3), (24.4, 9.8)]), '#E8EEF2')         # window
    f.line([(24.1, 4.0), (24.1, 10.6), (27.7, 10.6), (27.7, 4.0), (24.1, 4.0)])                      # door
    f.part(rbox(25.0, 6.4, 25.9, 6.7, 0.1))                                 # handle
    f.part(P([(28.0, 3.9), (32.6, 3.9), (32.8, 7.2), (31.6, 8.0), (28.0, 8.3)]))   # hood
    f.line([(28.4, 7.9), (31.4, 7.7)])
    for z in np.arange(4.4, 7.4, 0.45): f.line([(32.62, z), (32.78, z)])
    f.part(rbox(32.4, 2.5, 33.5, 3.9, 0.2))                                 # bumper
    f.part(rbox(32.1, 4.6, 32.7, 5.5, 0.15), '#E8EEF2')                     # headlight
    f.part(rbox(23.0, 3.6, 23.45, 13.4, 0.2))                               # exhaust stack
    f.part(rbox(22.8, 9.0, 23.65, 11.4, 0.2))                               # stack heat shield
    f.part(rbox(24.3, 2.1, 27.3, 3.7, 0.7))                                 # fuel tank
    f.part(rbox(28.3, 8.6, 28.7, 10.4, 0.1)); f.line([(28.0, 9.0), (28.3, 9.2)])   # mirror
    for x, z in ((24.4, 3.0), (24.4, 1.9)): f.line([(x - 0.3, z), (x + 1.4, z)])
    for x in (18.6, 22.2, 30.4):                                            # fenders
        a = np.linspace(math.pi * 0.95, math.pi * 0.05, 20); f.line([(x + 2.15 * math.cos(t), 1.65 + 2.15 * math.sin(t)) for t in a])
    wheel(18.6); wheel(22.2); wheel(30.4)
    return f.finish()

# ------------------------------------------------------------------ crawler crane (track centre at x=0, ground z=0, boom up to the left)
def crane(tip_dx, tip_dz):
    """tip_dx/tip_dz: boom tip position relative to the track centre (ft); boom foot at (-5, 9.5)."""
    f = Fig()
    # tracks
    f.part(rbox(-19.0, 0.0, 19.0, 5.2, 2.6))
    f.ring(rbox(-18.3, 0.7, 18.3, 4.5, 1.9))
    for x in np.arange(-16.0, 16.5, 4.0): f.ring(circ(x, 2.6, 1.1 if abs(x) < 16 else 1.6))
    for x in np.arange(-17.5, 18.0, 1.4): f.line([(x, 0.0), (x, 0.4)])
    # upper works
    f.part(box(-10.0, 5.2, 12.0, 6.4))                                      # turntable
    f.part(P([(-8.0, 6.4), (14.5, 6.4), (14.5, 15.0), (-2.0, 15.0), (-2.0, 13.0), (-8.0, 13.0)]))   # house
    for x in np.arange(0.0, 13.5, 1.5): f.line([(x, 8.0), (x, 13.5)])       # louvres
    f.part(box(14.5, 6.4, 21.0, 13.5))                                      # counterweight
    f.line([(14.5, 9.9), (21.0, 9.9)])
    f.part(P([(-13.5, 6.4), (-7.2, 6.4), (-7.2, 14.6), (-11.8, 14.6), (-13.5, 11.0)]))   # cab
    f.part(P([(-12.9, 10.6), (-8.0, 10.6), (-8.0, 13.9), (-11.5, 13.9)]), '#EEF1F3')     # cab glass
    # gantry (A-frame) + mast
    gt = (11.5, 27.0)
    f.part(P([(8.0, 15.0), (9.2, 15.0), (gt[0] + 0.5, gt[1]), (gt[0] - 0.5, gt[1])]))
    f.part(P([(15.5, 15.0), (16.7, 15.0), (gt[0] + 0.6, gt[1]), (gt[0] - 0.4, gt[1])]))
    # lattice boom: two chords tapering at both ends
    foot = np.array([-5.0, 9.5]); tip = np.array([tip_dx, tip_dz]); d = tip - foot; Lb = np.hypot(*d); e = d / Lb; nrm = np.array([-e[1], e[0]])
    def half(t): return 0.6 + 2.9 * min(1.0, t / 0.18, (1 - t) / 0.14)      # half depth (ft) along the boom
    ts = np.linspace(0, 1, 60)
    top = [foot + e * Lb * t + nrm * half(t) for t in ts]; bot = [foot + e * Lb * t - nrm * half(t) for t in ts]
    cw = 0.45
    for side in (1, -1):
        outer = [foot + e * Lb * t + side * nrm * half(t) for t in ts]
        inner = [foot + e * Lb * t + side * nrm * (half(t) - cw) for t in ts]
        f.part(Polygon(outer + inner[::-1]))
    n = int(Lb / 4.2); prev = None
    for k in range(n + 1):                                                  # lacing (zig-zag) + battens
        t = 0.02 + 0.96 * k / n; side = 1 if k % 2 == 0 else -1
        pnt = foot + e * Lb * t + side * nrm * (half(t) - cw)
        if prev is not None: f.line([prev, pnt])
        if k % 4 == 0: f.line([foot + e * Lb * t + nrm * (half(t) - cw), foot + e * Lb * t - nrm * (half(t) - cw)])
        prev = pnt
    f.part(circ(*foot, 1.0)); f.part(circ(*tip, 1.4)); f.ring(circ(*tip, 0.5))
    # pendants (gantry -> boom tip), two lines
    for o in (0.0, 0.7): f.line([(gt[0], gt[1] - o), tuple(tip + nrm * (0.8 - o))])
    f.line([gt, (gt[0] - 3, 15.0)])                                         # live mast tie
    return f.finish(), tuple(tip)

def hoist(tip, hook_z, unit_L, unit_H, fc):
    """hoist line, hook block, spreader + slings, hanging pink unit (relative to the crane frame)."""
    f = Fig(); hx = tip[0]
    f.line([(hx - 0.25, tip[1] - 1.4), (hx - 0.25, hook_z + 1.8)]); f.line([(hx + 0.25, tip[1] - 1.4), (hx + 0.25, hook_z + 1.8)])
    f.part(rbox(hx - 1.0, hook_z, hx + 1.0, hook_z + 2.0, 0.4))             # hook block
    f.line([(hx, hook_z), (hx, hook_z - 0.8)]); f.line([(hx, hook_z - 0.8), (hx + 0.5, hook_z - 1.3), (hx + 0.1, hook_z - 1.7)])
    sz = hook_z - 5.5                                                       # spreader bar
    f.line([(hx, hook_z - 1.2), (hx - unit_L * 0.42, sz)]); f.line([(hx, hook_z - 1.2), (hx + unit_L * 0.42, sz)])
    f.part(box(hx - unit_L / 2, sz - 0.45, hx + unit_L / 2, sz))
    ut = sz - 4.0
    for x in (hx - unit_L / 2 + 0.3, hx + unit_L / 2 - 0.3): f.line([(x, sz - 0.45), (x, ut)])
    unit(f, hx - unit_L / 2, ut - unit_H, unit_L, unit_H, fc)
    for x in (hx - 2.0, hx + 2.0): f.line([(x, ut - unit_H), (x, ut - unit_H - 6.0)])   # tag lines
    return f.finish()

def svg(items, fn, sil='#8E949B', inn='#B4B9BF', corr='#8E989F', lw=(0.75, 0.5, 0.25), pad=2.0, scale=20.0):
    xs = [p[0] for it in items for p in it['xy']]; zs = [p[1] for it in items for p in it['xy']]
    x0, x1, z0, z1 = min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad
    W_, H_ = (x1 - x0) * scale, (z1 - z0) * scale
    tr = lambda p: f'{(p[0] - x0) * scale:.2f},{(z1 - p[1]) * scale:.2f}'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_:.0f}" height="{H_:.0f}" viewBox="0 0 {W_:.1f} {H_:.1f}">']
    for it in items:
        pts = ' '.join(tr(p) for p in it['xy'])
        if it['kind'] == 'poly': out.append(f'<polygon points="{pts}" fill="{it["fc"]}" stroke="none"/>')
        else:
            c, w = {'sil': (sil, lw[0]), 'in': (inn, lw[1]), 'corr': (corr, lw[2])}[it['role']]
            out.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w * scale / 10:.2f}" stroke-linejoin="round" stroke-linecap="round"/>')
    out.append('</svg>'); open(fn, 'w').write('\n'.join(out))

if __name__ == '__main__':
    import sys, json
    a = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    T = truck()
    C, tip = crane(a.get('tip_dx', -100.0), a.get('tip_dz', 150.0))
    Hk = hoist(tip, a.get('hook_z', tip[1] - 12.0), 20.3, 10.0, a.get('pink', '#DDB7BF'))
    pickle.dump(dict(truck=T, crane=C + Hk, tip=tip), open('trees/construction_v2.pkl', 'wb'))
    svg(T, 'figs/Truck_v2.svg'); svg(C + Hk, 'figs/Crawler_Crane_v2.svg')
    print('truck items', len(T), 'crane items', len(C) + len(Hk), 'tip', tip)
