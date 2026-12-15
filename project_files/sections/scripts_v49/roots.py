# v49 (Cindi): hand-drawn-style tree roots after her reference sheet: a root flare, long tapered wandering roots that spread
# wide and dive down, secondary roots, fibrous tips. Feet, trunk base at (0,0), soil is z < 0.
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
LO, HI = -np.pi + 0.06, -0.06   # never grow upward

def _root(rng, p, ang, w, L, depth, polys, lines, grav):
    n = max(8, int(L / 0.25)); pts = [np.array(p, float)]; a = ang; da = 0.0
    for i in range(1, n + 1):
        da = 0.7 * da + rng.normal(0, 0.05); a = a + da + (-np.pi / 2 - a) * grav * 0.02
        a = min(max(a, LO), HI)
        q = pts[-1] + (L / n) * np.array([np.cos(a), np.sin(a)])
        if q[1] > -0.15: q[1] = -0.15; a = min(a, -0.2)
        pts.append(q)
    P_ = np.array(pts); t = np.linspace(0, 1, len(P_)); W_ = w * (1 - t) ** 0.85 + 0.03
    d = np.gradient(P_, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); nr = np.c_[-d[:, 1], d[:, 0]]
    if w > 0.09:
        g = Polygon(np.r_[P_ + nr * W_[:, None] / 2, (P_ - nr * W_[:, None] / 2)[::-1]]).buffer(0)
        if not g.is_empty: polys.append(g)
        if w > 0.45:   # bark line along the thick part
            k = int(len(P_) * 0.75); lines.append(('bark', P_[2:k] + nr[2:k] * (W_[2:k, None] * 0.18)))
    else:
        lines.append(('hair', P_))
    if depth <= 0 or w < 0.06:
        for _ in range(rng.integers(1, 3)):   # fibrous tips
            j = rng.integers(int(len(P_) * 0.6), len(P_)); aa = a + rng.normal(0, 0.8); q = [P_[j]]
            for _ in range(rng.integers(4, 8)):
                aa = min(max(aa + rng.normal(0, 0.3), LO), HI); q.append(q[-1] + rng.uniform(0.12, 0.25) * np.array([np.cos(aa), np.sin(aa)]))
            lines.append(('hair', np.array(q)))
        return
    for _ in range(rng.integers(2, 4)):   # secondary roots
        tt = rng.uniform(0.15, 0.8); j = int(tt * (len(P_) - 1)); s = rng.choice([-1, 1])
        _root(rng, P_[j], a + s * rng.uniform(0.3, 0.7), W_[j] * rng.uniform(0.4, 0.65), L * rng.uniform(0.3, 0.55) * (1 - 0.35 * tt), depth - 1, polys, lines, grav * 1.2)

def make_roots(seed, spread, deep, trunk):
    """spread = half width (ft), deep = reach down (ft), trunk = trunk width at grade (ft). -> (shapely body, [(kind, Nx2 line)])"""
    rng = np.random.default_rng(seed); polys = []; lines = []
    polys.append(Polygon([(-trunk * 0.5, 0.0), (trunk * 0.5, 0.0), (trunk * 1.05, -trunk * 0.45), (trunk * 0.4, -trunk * 0.9), (-trunk * 0.4, -trunk * 0.9), (-trunk * 1.05, -trunk * 0.45)]))
    nprim = int(rng.integers(6, 9))
    for k in range(nprim):
        f = (k + rng.uniform(0.25, 0.75)) / nprim            # 0 = far left .. 1 = far right
        ang = -np.pi + 0.15 + f * (np.pi - 0.3)               # fan from left-horizontal to right-horizontal
        diag = abs(np.cos(ang)); L = (spread / max(diag, 0.35) * 0.8) if diag > 0.55 else deep * rng.uniform(0.85, 1.05)
        w = trunk * (0.42 if diag > 0.55 else 0.5) * rng.uniform(0.8, 1.1)
        x0 = np.cos(ang) * trunk * 0.55; z0 = -trunk * 0.35
        _root(rng, (x0, z0), ang, w, L * rng.uniform(0.85, 1.1), 3, polys, lines, 0.35 if diag > 0.55 else 0.9)
    body = unary_union(polys).buffer(0.03, join_style=1).buffer(-0.03, join_style=1)
    body = unary_union([Polygon(g.exterior, [r for r in g.interiors if Polygon(r).area > 0.25]) for g in getattr(body, 'geoms', [body]) if g.geom_type == 'Polygon'])   # only tiny holes closed
    return body, lines
