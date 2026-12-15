# ADA bathroom annotated cutaway axon: numpy z-buffer fills + depth-tested vector edges, leaders + labels in matplotlib.
# usage: python3 axon.py OUT.png [az el]
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bath_geom import *
HERE = os.path.dirname(os.path.abspath(__file__))
MONT = fm.FontProperties(fname=HERE + '/fonts/mont500.ttf')
OUT = sys.argv[1]
az = math.radians(float(sys.argv[2]) if len(sys.argv) > 2 else -52); el = math.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 34)
v = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])   # toward camera (camera SE, above)
r = np.cross(-v, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, -v)
proj = lambda P: np.c_[np.asarray(P, float) @ r, np.asarray(P, float) @ u, np.asarray(P, float) @ v]
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
INK = '#1E2124'

POL = []   # (verts Nx3, colour, edges?:list of edge index pairs or 'all', alpha)
def quad(P, c, edges='all', a=1.0): POL.append((np.array(P, float), c, edges, a))
def box(x0, y0, z0, x1, y1, z1, c, a=1.0):
    X = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]
    for f in ([0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]):
        quad([X[i] for i in f], c, 'all', a)
def eprism(cx, cy, rx, ry, z0, z1, c, n=40):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); xs, ys = cx + rx * np.cos(t), cy + ry * np.sin(t)
    quad([[x, y, z1] for x, y in zip(xs, ys)], c); quad([[x, y, z0] for x, y in zip(xs, ys)], c)
    for i in range(n):
        j = (i + 1) % n; quad([[xs[i], ys[i], z0], [xs[j], ys[j], z0], [xs[j], ys[j], z1], [xs[i], ys[i], z1]], c, [])

# ---- scene: walls (cut low on the south + east sides so the fixtures read), floor, fixtures
CUTLO, CUTHI = 18.0, 96.0
TILEC, WALLC, CUTC = '#F1F0EC', '#F6F5F2', '#FFFFFF'
box(-EXT, -EXT, -9, W + PART, D + EXT, 0, '#E7E5E0')                         # floor build-up (CLT + radiant)
quad([[0, 0, 0.02], [W, 0, 0.02], [W, D, 0.02], [0, D, 0.02]], TILEC, [])
quad([[0, SHW_Y0, 0.04], [60, SHW_Y0, 0.04], [60, D, 0.04], [0, D, 0.04]], SAGE, [])
box(-EXT, -EXT, 0, 0, D + EXT, CUTHI, WALLC)                                  # west
box(-EXT, D, 0, W + PART, D + EXT, CUTHI, WALLC)                              # north
box(0, -EXT, 0, W + PART, 0, CUTLO, WALLC)                                    # south (cut low)
box(W, 0, 0, W + PART, DOOR[0], CUTLO, WALLC); box(W, DOOR[1], 0, W + PART, D, CUTLO, WALLC)   # east partition (cut low)
for n, x0, y0, z0, x1, y1, z1, c in B:
    if n == 'stub': box(x0, y0, z0, x1, y1, CUTHI, TILEC); continue
    if n == 'bowl': eprism(18.5, 18, 10.5, 7.5, 0, 15, WHITE); continue
    if n == 'seat': eprism(18.5, 18, 10.8, 7.9, 15, 17.5, WHITE); continue
    if n == 'mirror': continue   # on the cut-away south wall
    if n == 'rod': continue
    if n in ('back_bar', 'rear_bar', 'side_bar', 'end_bar', 'towel', 'slidebar'): box(x0, y0, z0, x1, y1, z1, BAR); continue
    box(x0, y0, z0, x1, y1, z1, c)
# clear floor + turning circle (translucent on the floor)
CL = []
for x0, y0, x1, y1, lab in CLR: CL.append(np.array([[x0, y0, 0.3], [x1, y0, 0.3], [x1, y1, 0.3], [x0, y1, 0.3]]))
t = np.linspace(0, 2 * np.pi, 72, endpoint=False); cx, cy, rr = TURN
CL.append(np.c_[cx + rr * np.cos(t), cy + rr * np.sin(t), np.full_like(t, 0.35)])

# ---- raster
allp = np.vstack([p for p, *_ in POL]); S = proj(allp)
PPI = 26.0
sx0, sx1 = S[:, 0].min() - 4, S[:, 0].max() + 4; sy0, sy1 = S[:, 1].min() - 4, S[:, 1].max() + 4
Wp, Hp = int((sx1 - sx0) * PPI), int((sy1 - sy0) * PPI)
topix = lambda Sp: np.c_[(Sp[:, 0] - sx0) * PPI, (sy1 - Sp[:, 1]) * PPI]
Z = np.full((Hp, Wp), -1e9); IMG = np.ones((Hp, Wp, 3)); ID = np.full((Hp, Wp), -1)
L = np.array([0.35, -0.55, 0.75]); L /= np.linalg.norm(L)
def raster(k, P, c, blend=None):
    Sp = proj(P); pix = topix(Sp)
    nrm = np.cross(P[1] - P[0], P[2] - P[0])
    if np.linalg.norm(nrm) < 1e-9:
        for i in range(2, len(P)):
            nrm = np.cross(P[1] - P[0], P[i] - P[0])
            if np.linalg.norm(nrm) > 1e-9: break
    nrm /= np.linalg.norm(nrm)
    if nrm @ v < 0: nrm = -nrm
    shade = 0.86 + 0.14 * max(nrm @ L, 0) if abs(nrm[2]) < 0.9 else 1.0
    x0 = max(int(pix[:, 0].min()), 0); x1 = min(int(pix[:, 0].max()) + 2, Wp); y0 = max(int(pix[:, 1].min()), 0); y1 = min(int(pix[:, 1].max()) + 2, Hp)
    if x1 <= x0 or y1 <= y0: return
    im = Image.new('1', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(im).polygon([(p[0] - x0, p[1] - y0) for p in pix], fill=1, outline=1)
    ys, xs = np.nonzero(np.array(im, bool))
    if not len(ys): return
    # depth plane in pixel space
    for i in range(2, len(pix)):
        A = np.c_[pix[[0, 1, i]], np.ones(3)]
        if abs(np.linalg.det(A)) > 1e-6: break
    else: return
    co = np.linalg.solve(A, Sp[[0, 1, i], 2]); d = co[0] * (xs + x0 + .5) + co[1] * (ys + y0 + .5) + co[2]
    zz = Z[ys + y0, xs + x0]; col = hexc(c) * shade
    if blend is None:
        ok = d > zz; Z[ys[ok] + y0, xs[ok] + x0] = d[ok]; IMG[ys[ok] + y0, xs[ok] + x0] = col; ID[ys[ok] + y0, xs[ok] + x0] = k
    else:
        ok = d >= zz - 0.05; IMG[ys[ok] + y0, xs[ok] + x0] = IMG[ys[ok] + y0, xs[ok] + x0] * (1 - blend) + col * blend
for k, (P, c, e, a) in enumerate(POL): raster(k, P, c)
for P in CL: raster(-2, P, FROST, blend=0.30)
# ---- edges: sample, keep visible
segs = []
for k, (P, c, e, a) in enumerate(POL):
    n = len(P); E = [(i, (i + 1) % n) for i in range(n)] if e == 'all' else ([(i, (i + 1) % n) for i in range(n)] if (len(P) > 4 and e != []) else e)
    for i, j in E:
        A, Bp = P[i], P[j]; m = max(int(np.linalg.norm(proj([A])[0, :2] - proj([Bp])[0, :2]) * PPI / 2), 2)
        tt = np.linspace(0, 1, m); Q = A + np.outer(tt, Bp - A); Sq = proj(Q); px = topix(Sq)
        xi = np.clip(px[:, 0].astype(int), 0, Wp - 1); yi = np.clip(px[:, 1].astype(int), 0, Hp - 1)
        vis = Sq[:, 2] >= Z[yi, xi] - 0.6
        run = None
        for q in range(m):
            if vis[q] and run is None: run = q
            if (not vis[q] or q == m - 1) and run is not None:
                end = q if vis[q] else q - 1
                if end > run: segs.append((px[run], px[end], c == BAR))
                run = None
# circle outlines dashed (drawn later)
img = (IMG * 255).astype(np.uint8)

# ---- compose on the 17x11 sheet with leaders
fig = plt.figure(figsize=(17, 11), dpi=200); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 17); ax.set_ylim(11, 0); ax.axis('off')
sc = 7.6 / max(Wp, Hp * 1.0) * 1.0; sc = min(7.8 / Hp, 9.0 / Wp); ox, oy = 8.5 - Wp * sc / 2, 1.9
ax.imshow(img, extent=(ox, ox + Wp * sc, oy + Hp * sc, oy), interpolation='lanczos', zorder=1)
from matplotlib.collections import LineCollection
ax.add_collection(LineCollection([[(ox + a[0] * sc, oy + a[1] * sc), (ox + b[0] * sc, oy + b[1] * sc)] for a, b, bar in segs],
                                 colors=INK, linewidths=[0.25 if bar else 0.45 for *_, bar in segs], zorder=3, capstyle='round'))
dash = []
for P in CL:   # dashed outlines of the clear spaces, depth-tested so walls hide them
    Q = np.vstack([P, P[:1]]); pts = np.vstack([np.linspace(Q[i], Q[i + 1], 60) for i in range(len(Q) - 1)])
    Sq = proj(pts); px = topix(Sq); xi = np.clip(px[:, 0].astype(int), 0, Wp - 1); yi = np.clip(px[:, 1].astype(int), 0, Hp - 1)
    vis = Sq[:, 2] >= Z[yi, xi] - 0.6
    for q in range(len(pts) - 1):
        if vis[q] and vis[q + 1] and (q // 6) % 2 == 0: dash.append([(ox + px[q, 0] * sc, oy + px[q, 1] * sc), (ox + px[q + 1, 0] * sc, oy + px[q + 1, 1] * sc)])
ax.add_collection(LineCollection(dash, colors='#7F98AA', linewidths=0.5, zorder=2))
def sp(x, y, z):
    q = topix(proj([[x, y, z]]))[0]; return ox + q[0] * sc, oy + q[1] * sc
NOTES = [  # anchor (world in), label, sub, side
 ((8, 75, 19), 'FOLDING SEAT', '16" deep, 17-19" high, end wall', 'L'),
 ((22, D - 1, 43), 'SHOWER CONTROLS', '38-48" high, 27" max from seat wall', 'L'),
 ((27, D - 1, 74), 'HAND SHOWER', '59" min hose on a slide bar', 'L'),
 ((36, D - 2, 34), 'SHOWER GRAB BARS', '33-36" high, back + end wall, not over seat', 'R'),
 ((30, SHW_Y0 + 3, 0.3), 'CURBLESS ROLL-IN SHOWER', '30" x 60", 1/2" max lip, linear drain', 'L'),
 ((2.2, 24, 34), 'REAR GRAB BAR', '36" long, 34" high', 'L'),
 ((18, 18, 17.5), 'TOILET', 'centreline 18" from side wall, seat 17-19"', 'L'),
 ((40, 2, 34), 'SIDE GRAB BAR', '42" long, 12" max from rear wall', 'L'),
 ((38, 3, 21.5), 'TOILET PAPER', '7-9" in front of bowl, 21" high', 'L'),
 ((79, 10, 34), 'LAVATORY', 'rim 34" max, 27" knee clearance, wrapped pipes', 'R'),
 ((62, 40, 0.4), 'TURNING SPACE', '60" diameter', 'R'),
 ((W + 3, 38, 0.5), 'POCKET DOOR', '3\'-0" opening, 32" min clear', 'R'),
 ((64.8, 86, 45), 'TOWEL BAR', '15-48" reach range', 'R'),
]
yl = {'L': 2.3, 'R': 2.3}
for (x, y, z), lab, sub, side in sorted(NOTES, key=lambda n: sp(*n[0])[1]):
    ax_, ay = sp(x, y, z)
    lx = 2.55 if side == 'L' else 14.45
    ly = max(yl[side], ay - 0.25); yl[side] = ly + 0.62
    ex = lx + (0.12 if side == 'L' else -0.12)
    ax.plot([ax_, ex], [ay, ly], color='#C98774', lw=0.5, zorder=5)
    ax.add_patch(plt.Circle((ax_, ay), 0.028, color='#C98774', zorder=6))
    ha = 'right' if side == 'L' else 'left'
    ax.text(lx, ly - 0.02, lab, fontproperties=MONT, fontsize=6.3, color='#A0644F', ha=ha, va='bottom', zorder=6)
    ax.text(lx, ly + 0.03, sub, fontproperties=MONT, fontsize=6.3, color='#354F52', ha=ha, va='top', zorder=6)
fig.savefig(OUT); fig.savefig(OUT[:-4] + '.pdf'); print('saved', OUT, Wp, Hp)
