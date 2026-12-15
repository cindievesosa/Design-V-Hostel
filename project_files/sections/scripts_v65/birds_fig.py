# v65 (Cindi 09:22): small flock of birds in flight, same graphic language as the people (white fill,
# grey silhouette 1.5x the light grey inside lines). Original geometry, units = feet, z up.
# Output: trees/birds_v1.pkl (list of birds: items, offset) + figs/Birds_v1.svg
import math, pickle, numpy as np
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, scale, translate
from construction_fig import Fig, svg

def bspline(pts, n=40):   # smooth open curve through control points (Chaikin)
    p = np.array(pts, float)
    for _ in range(4):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]): q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1]); p = np.array(q)
    return p

def wing(root, elbow, tip, chord, side):
    """tapered, swept wing: leading edge along a smooth spine, trailing edge offset by a chord that narrows to the tip."""
    sp = bspline([root, elbow, tip]); d = np.gradient(sp, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    nr = np.c_[-d[:, 1], d[:, 0]] * side; t = np.linspace(0, 1, len(sp))
    w = chord * (1 - t) ** 0.6 + 0.015
    lead = sp + nr * 0.02; trail = sp - nr * w[:, None]
    return Polygon(np.r_[lead, trail[::-1]]).buffer(0), sp, trail

def bird(pose, span=2.2, flip=False):
    """seen from a little below, wings spread: pose 'up' (raised), 'm' (gull M), 'down' (downstroke)."""
    f = Fig(); s = span / 2.2; h = 1.1 * s
    E = {'up': ((0.45, 0.42), (0.95, 0.95)), 'm': ((0.45, 0.28), (1.05, -0.05)), 'down': ((0.5, -0.05), (0.95, -0.55))}[pose]
    (ex, ez), (tx, tz) = E
    body = rotate(scale(Point(0, 0).buffer(1.0, quad_segs=24), 0.13 * s, 0.30 * s), 0, origin=(0, 0))
    body = translate(body, 0, -0.05 * s)
    head = Point(0, 0.30 * s).buffer(0.08 * s, quad_segs=16)
    tail = Polygon([(-0.07 * s, -0.30 * s), (-0.13 * s, -0.52 * s), (0.0, -0.47 * s), (0.13 * s, -0.52 * s), (0.07 * s, -0.30 * s)])
    W = []
    for side in (1, -1):
        g, sp, tr = wing((0.06 * s * side, 0.05 * s), (ex * h * side, ez * h), (tx * h * side, tz * h), 0.32 * s, -side)
        W.append((g, sp, tr))
    f.part(tail); f.part(W[0][0]); f.part(W[1][0]); f.part(body.union(head))
    for g, sp, tr in W:   # covert line + two primary separations near the tip
        k = int(len(sp) * 0.15); m = int(len(sp) * 0.7)
        f.line(sp[k:m] * 0.55 + tr[k:m] * 0.45)
        for j in (int(len(sp) * 0.8), int(len(sp) * 0.9)): f.line([tuple(sp[j] * 0.55 + tr[j] * 0.45), tuple(tr[j])])
    it = f.finish()
    if flip:
        for x in it: x['xy'] = [(-a, b) for a, b in x['xy']]
    return it

FLOCK = [  # (pose, span ft, dx ft, dz ft, flip)   - loose drifting group, slight size change for depth
    ('up', 2.4, 0.0, 0.0, False), ('m', 2.2, 3.0, -1.2, False), ('down', 2.0, 5.4, 0.7, False),
    ('m', 1.6, 1.4, 2.4, True), ('up', 1.5, 6.4, -2.2, True)]

if __name__ == '__main__':
    B = [dict(items=bird(p, sp, fl), dx=dx, dz=dz) for p, sp, dx, dz, fl in FLOCK]
    pickle.dump(B, open('trees/birds_v1.pkl', 'wb'))
    allit = []
    for b in B:
        for x in b['items']: allit.append(dict(x, xy=[(a + b['dx'], c + b['dz']) for a, c in x['xy']]))
    svg(allit, 'figs/Birds_v1.svg', lw=(0.3, 0.2, 0.1), scale=60.0, pad=0.5)
    print('birds', len(B))
