# ADA bathroom sheets: plan, 4 interior elevations (2 sheets), all vector via matplotlib -> PNG 3400x2200 + PDF.
# usage: python3 draw.py OUTDIR VERSION
import sys, os, math
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, Circle, Polygon, Ellipse, FancyBboxPatch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bath_geom import *

HERE = os.path.dirname(os.path.abspath(__file__))
fm.fontManager.addfont(HERE + '/fonts/mont500.ttf')
MONT = fm.FontProperties(fname=HERE + '/fonts/mont500.ttf')
OUT, VER = sys.argv[1], sys.argv[2]
INK, DIM, LBL = '#1E2124', '#354F52', '#52796F'
FT = lambda v: (f"{int(v//12)}'-{v%12:g}\"" if v >= 12 else f'{v:g}"').replace('.5"', ' 1/2"')

def sheet():
    fig = plt.figure(figsize=(17, 11), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 17); ax.set_ylim(0, 11); ax.axis('off')
    return fig, ax

def txt(ax, x, y, s, size=6.5, col=DIM, **kw):
    ax.text(x, y, s, fontproperties=MONT, fontsize=size, color=col, **kw)

def dim(ax, p, q, off, label=None, side=1, size=6.5):
    """aligned dimension p->q (paper in), offset off (paper in) to the left of p->q."""
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); t = d / L; n = np.array([-t[1], t[0]])
    a, b = p + n * off, q + n * off
    ax.plot([a[0], b[0]], [a[1], b[1]], color=DIM, lw=0.45, zorder=20)
    for s0, e in ((p, a), (q, b)):   # extension lines
        g = np.sign(off) * 0.04
        ax.plot([s0[0] + n[0] * g, e[0] + n[0] * g * 1.6], [s0[1] + n[1] * g, e[1] + n[1] * g * 1.6], color=DIM, lw=0.3, zorder=20)
        k = (t + n) / math.sqrt(2) * 0.045
        ax.plot([e[0] - k[0], e[0] + k[0]], [e[1] - k[1], e[1] + k[1]], color=DIM, lw=0.9, zorder=20)
    m = (a + b) / 2 + n * 0.07 * (1 if off >= 0 else -1)
    ang = math.degrees(math.atan2(t[1], t[0]))
    if ang > 90.1 or ang < -89.9: ang += 180
    ax.text(m[0], m[1], label, fontproperties=MONT, fontsize=size, color=DIM, rotation=ang, ha='center',
            va='bottom' if off >= 0 else 'top', rotation_mode='anchor', zorder=21)

def scalebar(ax, x, y, s, lab):
    fts = [0, 1, 2, 4]
    for i in range(3):
        ax.add_patch(Rectangle((x + fts[i] * 12 * s, y), (fts[i + 1] - fts[i]) * 12 * s, 0.05,
                               fc=INK if i % 2 == 0 else 'white', ec=INK, lw=0.4))
    for f in fts: txt(ax, x + f * 12 * s, y + 0.09, str(f), 6, INK, ha='center')
    txt(ax, x + 4 * 12 * s + 0.12, y - 0.01, 'FEET', 6, INK)
    txt(ax, x, y - 0.2, lab, 6, INK)

# ---------------------------------------------------------------- PLAN
def plan():
    fig, ax = sheet(); s = 0.75 / 12   # 3/4" = 1'-0"
    ox, oy = 8.5 - W * s / 2, 5.0 - D * s / 2
    P = lambda x, y: (ox + x * s, oy + y * s)
    def rect(x0, y0, x1, y1, **kw): ax.add_patch(Rectangle(P(x0, y0), (x1 - x0) * s, (y1 - y0) * s, **kw))
    # floor tile 12x12 + shower floor
    rect(0, 0, W, D, fc=WHITE, ec='none', zorder=1)
    for g in np.arange(12, W, 12): ax.plot(*zip(P(g, 0), P(g, D)), color='#E1DFDA', lw=0.3, zorder=1)
    for g in np.arange(12, D, 12): ax.plot(*zip(P(0, g), P(W, g)), color='#E1DFDA', lw=0.3, zorder=1)
    rect(0, SHW_Y0, 60, D, fc=SAGE, ec='none', alpha=0.55, zorder=1.5)
    # clear floor spaces
    for x0, y0, x1, y1, lab in CLR:
        rect(x0, y0, x1, y1, fc=FROST, alpha=0.28, ec='none', zorder=2)
        rect(x0, y0, x1, y1, fc='none', ec='#7F98AA', lw=0.5, ls=(0, (4, 3)), zorder=2.1)
    cx, cy, r = TURN
    ax.add_patch(Circle(P(cx, cy), r * s, fc=FROST, alpha=0.35, ec='none', zorder=2.2))
    ax.add_patch(Circle(P(cx, cy), r * s, fc='none', ec='#7F98AA', lw=0.6, ls=(0, (4, 3)), zorder=2.3))
    # fixtures (below the 4'-0" cut): white, fine linework
    fine = dict(ec=INK, lw=0.35, zorder=5)
    for n, x0, y0, z0, x1, y1, z1, c in B:
        if n in ('stub',): continue
        if n == 'bowl':
            ax.add_patch(Ellipse(P(18.5, 18), 21 * s, 15 * s, fc=WHITE, **fine))
            ax.add_patch(Ellipse(P(19.5, 18), 13 * s, 9 * s, fc='none', **fine)); continue
        if n == 'seat': continue
        if n == 'lav':
            rect(x0, y0, x1, y1, fc=WHITE, **fine)
            ax.add_patch(FancyBboxPatch(P(70.5, 4), 17 * s, 12 * s, boxstyle='round,pad=0,rounding_size=0.08', fc='none', **fine)); continue
        if n in ('pipe', 'mirror', 'head', 'ctrl', 'slidebar', 'tp', 'flush', 'drain'):
            if n == 'drain': rect(x0, y0, x1, y1, fc='#D6DBDE', **fine)
            if n == 'tp': rect(x0, y0, x1, y1, fc=WHITE, **fine)
            if n == 'ctrl': rect(x0, y0, x1, y1, fc=BAR, ec=BAR, lw=0.3, zorder=6)
            if n == 'slidebar': rect(x0, y0, x1, y1, fc=BAR, ec=BAR, lw=0.3, zorder=6)
            continue
        if n == 'rod': ax.plot(*zip(P(0, SHW_Y0), P(60, SHW_Y0)), color=INK, lw=0.4, ls=(0, (6, 2, 1, 2)), zorder=6); continue
        if c == BAR: rect(x0, y0, x1, y1, fc=BAR, ec=BAR, lw=0.3, zorder=6); continue
        rect(x0, y0, x1, y1, fc=WOOD if c == WOOD else WHITE, **fine)
    # walls (cut): white fill, thick black outline
    wk = dict(fc='white', ec=INK, lw=1.6, zorder=10, joinstyle='miter')
    outer = [(-EXT, -EXT), (W + PART, -EXT), (W + PART, DOOR[0]), (W, DOOR[0]), (W, 0), (0, 0), (0, D), (W, D),
             (W, DOOR[1]), (W + PART, DOOR[1]), (W + PART, D + EXT), (-EXT, D + EXT)]
    ax.add_patch(Polygon([P(*p) for p in outer], **wk))
    rect(60, SHW_Y0, 64, D, fc='white', ec=INK, lw=1.2, zorder=10)
    ax.add_patch(Rectangle(P(60.6, SHW_Y0 + 0.6), 2.8 * s, (D - SHW_Y0) * s, fc='white', ec='none', zorder=11))  # merge stub into wall
    # pocket: cavity + door leaf in the pocket
    rect(W + 1.5, DOOR[1], W + 4.5, DOOR[1] + 37, fc='white', ec=INK, lw=0.5, zorder=11)
    rect(W + 2.2, DOOR[1] - 2, W + 3.8, DOOR[1] + 36, fc=CHALK, ec=INK, lw=0.4, zorder=12)
    # corrugated polycarbonate skin outside the unit walls
    def wave(a, b, off, axis):
        t = np.linspace(a, b, int((b - a) / 0.6) + 2); w = off + 0.9 * np.sin(t / 2.4 * 2 * np.pi)
        pts = [P(w_, t_) if axis == 'y' else P(t_, w_) for t_, w_ in zip(t, w)]
        ax.plot(*zip(*pts), color='#8E959A', lw=0.4, zorder=9)
    wave(-EXT - 2, D + EXT + 2, -EXT - 2.2, 'y'); wave(-EXT - 2, W + PART, -EXT - 2.2, 'x'); wave(-EXT - 2, W + PART, D + EXT + 2.2, 'x')
    # labels in the clearances (small caps)
    lab = dict(size=5.2, col='#4F6B7E', ha='center', va='center', zorder=30)
    for x0, y0, x1, y1, l in CLR:
        if l.startswith('WC'): txt(ax, *P(28, 44), l, **lab)
        elif l.startswith('LAV'): txt(ax, *P(79, 33), l, **lab)
        else: txt(ax, *P(30, SHW_Y0 - 9), l, **lab)
    txt(ax, *P(cx, cy + 4), '60" TURNING SPACE', **lab)
    txt(ax, *P(30, D - 12), 'ROLL-IN SHOWER', size=5.2, col='#4C6650', ha='center', va='center', zorder=30)
    # dimensions
    dim(ax, P(0, D + EXT), P(W, D + EXT), 0.35, FT(W) + ' CLEAR')
    dim(ax, P(-EXT, 0), P(-EXT, D), 0.35, FT(D) + ' CLEAR')
    dim(ax, P(0, D + EXT), P(60, D + EXT), 0.15, '60" SHOWER')
    dim(ax, P(W + PART, DOOR[0]), P(W + PART, DOOR[1]), -0.3, '3\'-0" OPENING')
    dim(ax, P(W + PART, 0), P(W + PART, DOOR[0]), -0.3, FT(DOOR[0]))
    dim(ax, P(W + PART, SHW_Y0), P(W + PART, D), -0.3, '30"')
    dim(ax, P(0, -EXT), P(12, -EXT), -0.2, '12"')
    dim(ax, P(12, -EXT), P(54, -EXT), -0.2, '42" GRAB BAR')
    dim(ax, P(67, -EXT), P(91, -EXT), -0.2, 'LAV')
    dim(ax, P(-EXT, 0), P(-EXT, 18), 0.12, '18" CL')
    dim(ax, P(-EXT, 6), P(-EXT, 42), 0.62, '36" GRAB BAR', size=6)
    dim(ax, P(0, 72), P(16, 72), 0.05, '16"', size=5.5)
    scalebar(ax, 11.6, 0.9, s, '3/4" = 1\'-0"')
    fig.savefig(f'{OUT}/ADA_Bathroom_Plan_{VER}.png'); fig.savefig(f'{OUT}/ADA_Bathroom_Plan_{VER}.pdf'); plt.close(fig)

# ---------------------------------------------------------------- ELEVATIONS
# view: (name, u-axis fn of box -> (u0,u1), depth fn -> near/far, filter, width, left/right cut walls)
VIEWS = {
 'South': dict(u=lambda b: (W - b[4], W - b[1]), dep=lambda b: b[2], keep=lambda b: b[0] in ('cistern','bowl','seat','flush','side_bar','tp','lav','faucet','pipe','mirror'), Wd=W),     # facing south, left = east
 'West':  dict(u=lambda b: (b[2], b[5]), dep=lambda b: b[1], keep=lambda b: b[0] in ('cistern','bowl','seat','flush','rear_bar','seat_sh','tp'), Wd=D),             # facing west, left = south
 'North': dict(u=lambda b: (b[1], b[4]), dep=lambda b: D - b[5], keep=lambda b: b[0] in ('seat_sh','ctrl','slidebar','head','back_bar','end_bar','hook'), Wd=W),     # facing north, left = west
 'East':  dict(u=lambda b: (D - b[5], D - b[2]), dep=lambda b: W - b[4], keep=lambda b: b[0] in ('stub','towel','hook','lav','faucet','pipe','mirror'), Wd=D), # facing east, left = north
}
def wall_items(v):
    out = []
    for n, x0, y0, z0, x1, y1, z1, c in B:
        bb = (n, x0, y0, z0, x1, y1, z1)
        if n in ('drain', 'rod') : continue
        if not VIEWS[v]['keep'](bb): continue
        u0, u1 = VIEWS[v]['u'](bb); out.append((VIEWS[v]['dep'](bb), n, u0, u1, z0, z1, c))
    return sorted(out, key=lambda o: o[0])   # dep = distance from the viewed wall: smallest drawn first (farthest from viewer)

def elevation(ax, v, ox, oy, s):
    V = VIEWS[v]; Wd = V['Wd']
    P = lambda u, z: (ox + u * s, oy + z * s)
    def rect(u0, z0, u1, z1, **kw): ax.add_patch(Rectangle(P(u0, z0), (u1 - u0) * s, (z1 - z0) * s, **kw))
    # wall surface + tile (wet zone 0..84" tiled, white paint above)
    rect(0, 0, Wd, H, fc='white', ec='none', zorder=1)
    rect(0, 0, Wd, 84, fc=TILE, ec='none', zorder=1)
    for g in np.arange(12, 84, 12): ax.plot(*zip(P(0, g), P(Wd, g)), color='#DEDCD7', lw=0.3, zorder=1.1)
    for g in np.arange(24, Wd, 24): ax.plot(*zip(P(g, 0), P(g, 84)), color='#DEDCD7', lw=0.3, zorder=1.1)
    # shower zone tint on the wall
    if v == 'North': rect(0, 0, 60, 84, fc=SAGE, alpha=0.5, ec='none', zorder=1.2)
    if v == 'West':  rect(SHW_Y0, 0, D, 84, fc=SAGE, alpha=0.5, ec='none', zorder=1.2)
    if v == 'East':  rect(0, 0, D - SHW_Y0, 84, fc=SAGE, alpha=0.35, ec='none', zorder=1.2)
    if v == 'East':   # door opening + header (looking at the partition; opening shows the bedroom beyond as blank)
        u0, u1 = D - DOOR[1], D - DOOR[0]
        rect(u0, 0, u1, DOOR[2], fc='#F7F6F3', ec=INK, lw=0.6, zorder=1.3)
        rect(u0 - 37, 0, u0, DOOR[2], fc='none', ec=INK, lw=0.35, ls=(0, (4, 3)), zorder=1.3)   # pocket (hidden)
        ax.plot(*zip(P(u0 + 1.5, 36), P(u0 + 1.5, 42)), color=BAR, lw=1.4, zorder=1.4)            # D-pull 36-42"
    for dep, n, u0, u1, z0, z1, c in wall_items(v):
        lw = 0.4
        if n == 'stub' and v in ('North', 'West'):
            continue
        if n == 'stub':   # east view: stub face is the shower end wall seen from the room side
            rect(u0, z0, u1, z1, fc=TILE, ec=INK, lw=0.4, zorder=2); continue
        if n == 'mirror': rect(u0, z0, u1, z1, fc=GLASS, ec=INK, lw=0.4, zorder=3 + dep / 1000); continue
        if n == 'bowl' and v == 'South':   # side profile of the bowl
            ax.add_patch(Polygon([P(*p) for p in [(W - 8, 15), (W - 28, 15), (W - 26, 9), (W - 20, 4), (W - 18, 0), (W - 10, 0), (W - 8, 6)]],
                                 fc=WHITE, ec=INK, lw=lw, zorder=3)); continue
        if n == 'bowl' and v == 'West':
            ax.add_patch(Polygon([P(*p) for p in [(10.5, 15), (25.5, 15), (24, 7), (21, 0), (15, 0), (12, 7)]], fc=WHITE, ec=INK, lw=lw, zorder=3.5)); continue
        rect(u0, z0, u1, z1, fc=c, ec=INK if c != BAR else BAR, lw=lw, zorder=3 + dep / 1000)
        if n == 'lav' and v in ('South',):
            ax.add_patch(Polygon([P(*p) for p in [(W - 89, 34), (W - 69, 34), (W - 71, 29.5), (W - 87, 29.5)]], fc='none', ec=INK, lw=0.3, ls=(0, (3, 2)), zorder=4))
    # cut: floor + ceiling slabs and the two side walls
    ck = dict(fc='white', ec=INK, lw=1.4, zorder=10, joinstyle='miter')
    left_t = PART if v in ('South', 'North') and v == 'South' else EXT
    lt = PART if v == 'South' else EXT
    rt = PART if v == 'North' else EXT
    ax.add_patch(Polygon([P(*p) for p in [(-lt, -9), (Wd + rt, -9), (Wd + rt, H + 10), (-lt, H + 10), (-lt, -9), (0, 0), (0, H), (Wd, H), (Wd, 0), (0, 0)]],
                         fc='white', ec='none', zorder=9))
    rect(-lt, -9, Wd + rt, 0, **ck); rect(-lt, H, Wd + rt, H + 10, **ck); rect(-lt, 0, 0, H, **ck); rect(Wd, 0, Wd + rt, H, **ck)
    for z in (-3,):  # radiant layer line
        ax.plot(*zip(P(-lt, z), P(Wd + rt, z)), color=INK, lw=0.3, zorder=11)
    if v == 'North': rect(60, 0, 64, H, fc='white', ec=INK, lw=0.6, zorder=8)   # stub seen edge-on
    if v == 'North': ax.plot(*zip(P(0, 80.5), P(60, 80.5)), color=INK, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=8)   # curtain rod
    if v == 'West':  # stub edge in the distance not shown; shower curtain rod section
        ax.add_patch(Circle(P(SHW_Y0, 80.5), 0.6 * s, fc=BAR, ec='none', zorder=8))
    return P

def elev_sheet(views, name):
    fig, ax = sheet(); s = 0.5 / 12
    xs = [2.0, 9.6]
    for (v, title), x in zip(views, xs):
        Wd = VIEWS[v]['Wd']; ox = x + (6.0 - Wd * s) / 2 + 0.3; oy = 2.6
        P = elevation(ax, v, ox, oy, s)
        txt(ax, ox - 0.4, oy - 1.15, title, 8.5, INK)
        yield v, ax, P, s, Wd
    scalebar(ax, 13.6, 0.9, s, '1/2" = 1\'-0"')
    fig.savefig(f'{OUT}/{name}_{VER}.png'); fig.savefig(f'{OUT}/{name}_{VER}.pdf'); plt.close(fig)

def hdims(ax, P, items, x_at, side=-1, base=0):
    """vertical height dims from floor at u=x_at; items = [(z, label)], stacked offsets."""
    for i, (z, lab) in enumerate(items):
        dim(ax, P(x_at, 0), P(x_at, z), side * (0.18 + 0.32 * i), lab, size=5.8)

def elevations():
    for v, ax, P, s, Wd in elev_sheet([('South', 'South Wall: Toilet + Lavatory'), ('West', 'West Wall: Toilet + Shower Seat')], 'ADA_Bathroom_Elevations_1'):
        if v == 'South':
            hdims(ax, P, [(17.5, '17 1/2" SEAT'), (34, '34" BAR')], W + EXT, side=-1)
            dim(ax, P(-PART, 0), P(-PART, 27), 0.18, '27" KNEE', size=5.8)
            dim(ax, P(-PART, 0), P(-PART, 34), 0.5, '34" RIM', size=5.8)
            dim(ax, P(-PART, 0), P(-PART, 40), 0.82, '40" MIRROR', size=5.8)
            dim(ax, P(W - 41, 0), P(W - 41, 21.5), -0.12, '21" TP', size=5.5)
            dim(ax, P(W - 54, H + 10), P(W - 12, H + 10), 0.2, '42" GRAB BAR', size=5.8)
            dim(ax, P(W - 12, H + 10), P(W, H + 10), 0.2, '12"', size=5.8)
            dim(ax, P(0, -9), P(W, -9), -0.3, FT(W), size=6.5)
        else:
            hdims(ax, P, [(17.5, '17 1/2" SEAT'), (34, '34" BAR')], -EXT, side=1)
            dim(ax, P(D + EXT, 0), P(D + EXT, 19), -0.18, '19" SEAT', size=5.8)
            dim(ax, P(6, H + 10), P(42, H + 10), 0.2, '36" GRAB BAR', size=5.8)
            dim(ax, P(0, H + 10), P(18, H + 10), 0.55, '18" CL', size=5.8)
            dim(ax, P(SHW_Y0 + 3, H + 10), P(D, H + 10), 0.2, '27" SEAT', size=5.8)
            dim(ax, P(0, -9), P(D, -9), -0.3, FT(D), size=6.5)
    for v, ax, P, s, Wd in elev_sheet([('North', 'North Wall: Roll-In Shower'), ('East', 'East Wall: Door + Accessories')], 'ADA_Bathroom_Elevations_2'):
        if v == 'North':
            hdims(ax, P, [(19, '19" SEAT'), (34, '34" BAR'), (43, '43" CONTROLS')], -EXT, side=1)
            dim(ax, P(0, H + 10), P(22, H + 10), 0.2, '22" (27" MAX)', size=5.8)
            dim(ax, P(18, H + 10), P(54, H + 10), 0.55, '36" GRAB BAR', size=5.8)
            dim(ax, P(0, -9), P(60, -9), -0.3, '60" ROLL-IN SHOWER', size=6.5)
            dim(ax, P(60, -9), P(W, -9), -0.3, FT(W - 60), size=6.5)
        else:
            u0, u1 = D - DOOR[1], D - DOOR[0]
            dim(ax, P(u0, -9), P(u1, -9), -0.3, '3\'-0" CLEAR', size=6.5)
            dim(ax, P(u1, -9), P(D, -9), -0.3, FT(DOOR[0]), size=6.5)
            dim(ax, P(D + EXT, 0), P(D + EXT, DOOR[2]), -0.18, "6'-8\" DOOR", size=5.8)
            hdims(ax, P, [(44.75, '45" TOWEL'), (48, '48" HOOK')], -EXT, side=1)

plan(); elevations(); print('done')
