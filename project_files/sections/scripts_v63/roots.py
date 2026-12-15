# v49 (Cindi): hand-drawn-style tree roots after her reference sheet: a root flare, long tapered wandering roots that spread
# wide and dive down, secondary roots, fibrous tips. Feet, trunk base at (0,0), soil is z < 0.
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
LO, HI = -np.pi + 0.06, -0.06   # never grow upward

def _root(rng, p, ang, w, L, depth, polys, lines, grav, simple=False):
    n = 24 if simple else max(8, int(L / 0.25)); pts = [np.array(p, float)]; a = ang; da = 0.0
    for i in range(1, n + 1):
        da = 0.7 * da + rng.normal(0, 0.05); a = a + da + (-np.pi / 2 - a) * grav * 0.02
        a = min(max(a, LO), HI)
        q = pts[-1] + (L / n) * np.array([np.cos(a), np.sin(a)])
        if q[1] > -0.05 * max(w, 0.1): q[1] = -0.05 * max(w, 0.1); a = min(a, -0.2)
        pts.append(q)
    P_ = np.array(pts); t = np.linspace(0, 1, len(P_)); W_ = w * (1 - t) ** 0.85 + (w * 0.06 if simple else 0.03)
    d = np.gradient(P_, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); nr = np.c_[-d[:, 1], d[:, 0]]
    if simple or w > 0.09:
        g = Polygon(np.r_[P_ + nr * W_[:, None] / 2, (P_ - nr * W_[:, None] / 2)[::-1]]).buffer(0)
        if not g.is_empty: polys.append(g)
        if not simple and w > 0.45:   # bark line along the thick part
            k = int(len(P_) * 0.75); lines.append(('bark', P_[2:k] + nr[2:k] * (W_[2:k, None] * 0.18)))
    else:
        lines.append(('hair', P_))
    if simple and depth <= 0: return
    if not simple and (depth <= 0 or w < 0.06):
        for _ in range(rng.integers(1, 3)):   # fibrous tips
            j = rng.integers(int(len(P_) * 0.6), len(P_)); aa = a + rng.normal(0, 0.8); q = [P_[j]]
            for _ in range(rng.integers(4, 8)):
                aa = min(max(aa + rng.normal(0, 0.3), LO), HI); q.append(q[-1] + rng.uniform(0.12, 0.25) * np.array([np.cos(aa), np.sin(aa)]))
            lines.append(('hair', np.array(q)))
        return
    for _ in range((rng.integers(1, 4) if depth >= 2 else rng.integers(0, 3)) if simple else rng.integers(2, 4)):   # secondary roots (v63: slim roots fork 1-3x, then again)
        tt = rng.uniform(0.15, 0.8); j = int(tt * (len(P_) - 1)); s = rng.choice([-1, 1])
        if simple and depth >= 2:   # v63: alternate sides + low gravity so forks fan out instead of re-joining their parent
            s = 1 if (_ % 2 == 0) == (rng.random() < 0.5) else -1
            aj = float(np.arctan2(d[j, 1], d[j, 0]))   # local direction at the fork, not the tip
            _root(rng, P_[j], aj + s * rng.uniform(0.6, 1.05), W_[j] * rng.uniform(0.45, 0.65), L * rng.uniform(0.35, 0.55) * (1 - 0.35 * tt), depth - 1, polys, lines, grav * 0.5, simple)
            continue
        _root(rng, P_[j], a + s * (rng.uniform(0.5, 0.95) if simple else rng.uniform(0.3, 0.7)), W_[j] * rng.uniform(0.45, 0.7), L * (rng.uniform(0.4, 0.65) if simple else rng.uniform(0.3, 0.55)) * (1 - 0.35 * tt), depth - 1, polys, lines, grav * 1.2, simple)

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

# v50 (Cindi: "too many roots, all the same, more roots than trees"): ONE simple root form per species, outline + white fill only,
# repeated trees reuse their species' form scaled to the tree. Designed for a tree of height 1 (scale by tree height).
SPECIES_ROOTS = {
    # name: (seed, half spread, reach down, trunk, primaries, branching levels, taproot)
    'Pine 15 m':            (11, 0.18, 0.26, 0.038, 4, 2, True),    # narrow + deep: a strong taproot and a few laterals
    'Large deciduous 18 m': (23, 0.36, 0.17, 0.050, 7, 2, False),   # broad, heart-shaped, thick laterals
    'Birch 14 m':           (37, 0.30, 0.10, 0.034, 8, 1, False),   # shallow, wide, many thinner roots
}
def species_roots(name):
    seed, sp, dp, tr, npr, lev, tap = SPECIES_ROOTS.get(name, SPECIES_ROOTS['Large deciduous 18 m'])
    rng = np.random.default_rng(seed); polys = []; lines = []
    polys.append(Polygon([(-tr * 0.5, 0.0), (tr * 0.5, 0.0), (tr * 1.05, -tr * 0.45), (tr * 0.4, -tr * 0.9), (-tr * 0.4, -tr * 0.9), (-tr * 1.05, -tr * 0.45)]))
    for k in range(npr):
        f = (k + 0.5) / npr; ang = -np.pi + 0.2 + f * (np.pi - 0.4); diag = abs(np.cos(ang))
        L = min(sp / max(diag, 0.35) * 0.85, dp * 1.3 / max(abs(np.sin(ang)), 0.15)) if diag > 0.5 else dp
        w = tr * (0.34 if diag > 0.5 else 0.4)
        _root(rng, (np.cos(ang) * tr * 0.55, -tr * 0.35), ang, w, L * rng.uniform(0.85, 1.1), lev, polys, lines, 0.35 if diag > 0.5 else 0.9, simple=True)
    if tap: _root(rng, (0, -tr * 0.5), -np.pi / 2, tr * 0.5, dp * 1.15, lev, polys, lines, 1.2, simple=True)
    body = unary_union(polys).buffer(0.0015, join_style=1).buffer(-0.0015, join_style=1)
    return unary_union([Polygon(g.exterior, [r for r in g.interiors if Polygon(r).area > 1e-4]) for g in getattr(body, 'geoms', [body]) if g.geom_type == 'Polygon'])

# v52 (Cindi "curation job"): much simpler roots, every one unique, sized + aligned to the drawn trunk.
STYLE = {'Pine 15 m': (0.16, 0.24, 4, True), 'Large deciduous 18 m': (0.30, 0.15, 5, False), 'Birch 14 m': (0.26, 0.10, 5, False)}
def simple_roots(seed, name, hm, trunk, wk=1.0, lk=1.0, slim=False):   # v62 (Cindi 09:12): wk thins the roots, lk shortens them
    """hm = tree height and trunk = drawn trunk width, both in the same units (page feet). Returns a shapely body, base at (0,0)."""
    sp, dp, npr, tap = STYLE.get(name, STYLE['Large deciduous 18 m']); rng = np.random.default_rng(seed)
    sp *= hm * lk * rng.uniform(0.85, 1.15); dp *= hm * lk * rng.uniform(0.85, 1.15); npr = int(npr + rng.integers(-1, 2))
    tr = trunk; lines = []
    if slim:   # v63 (Cindi 09:14): no chunky flare - the trunk tapers straight into the roots
        polys = [Polygon([(-tr * 0.5, 0.0), (tr * 0.5, 0.0), (tr * 0.42, -tr * 0.3), (tr * 0.16, -tr * 0.62), (-tr * 0.16, -tr * 0.62), (-tr * 0.42, -tr * 0.3)])]; npr += 2
    else:
        polys = [Polygon([(-tr * 0.5, 0.0), (tr * 0.5, 0.0), (tr * 0.95, -tr * 0.5), (tr * 0.35, -tr * 0.95), (-tr * 0.35, -tr * 0.95), (-tr * 0.95, -tr * 0.5)])]
    angs = np.sort(-np.pi + 0.25 + (np.arange(npr) + rng.uniform(0.2, 0.8, npr)) / npr * (np.pi - 0.5))
    for ang in angs:
        diag = abs(np.cos(ang)); L = min(sp / max(diag, 0.35) * 0.9, dp * 1.25 / max(abs(np.sin(ang)), 0.15)) if diag > 0.5 else dp
        _root(rng, (np.cos(ang) * tr * (0.3 if slim else 0.4), -tr * 0.3), ang, tr * wk * rng.uniform(0.3, 0.42), L * rng.uniform(0.85, 1.1), 2 if slim else 1, polys, lines, 0.35 if diag > 0.5 else 0.9, simple=True)
    if tap: _root(rng, (0, -tr * 0.5), -np.pi / 2 + rng.normal(0, 0.1), tr * wk * 0.45, dp * 1.1, 2 if slim else 1, polys, lines, 1.2, simple=True)
    e = tr * 0.04; body = unary_union(polys).buffer(e, join_style=1).buffer(-e, join_style=1)
    return unary_union([Polygon(g.exterior) for g in getattr(body, 'geoms', [body]) if g.geom_type == 'Polygon'] if False else [g for g in getattr(body, 'geoms', [body]) if g.geom_type == 'Polygon'])
