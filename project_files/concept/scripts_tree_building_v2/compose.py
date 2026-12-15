# Concept diagram v1: pastel tree (left) <-> exploded axon (right), 6 linked pairs.
# usage: python3 compose.py tree_v7.png ax1.png ax1_view.json people.pkl font.ttf out_stem
import sys, json, pickle, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Ellipse, Polygon, Circle
from PIL import Image
TREE, AX, VIEW, PEOPLE, FONT, STEM = sys.argv[1:7]
import os
LABELS = os.environ.get('LABELS', '1') == '1'
fm.fontManager.addfont(FONT); FN = fm.FontProperties(fname=FONT).get_name()
PW, PH, DPI = 5100, 3300, 300
PAPER = (246 / 255, 245 / 255, 241 / 255)
fig = plt.figure(figsize=(PW / DPI, PH / DPI), dpi=DPI)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(PH, 0); ax.axis('off')
fig.patch.set_facecolor(PAPER)

# ---- tree (v7 without its title, trimmed to content)
t = np.asarray(Image.open(TREE).convert('RGB'))[190:]
cx0, cx1 = 150, 1560
t = t[:, cx0:cx1]
th, tw = t.shape[:2]
TS = 2880 / th
TX, TY = 120, 360
ax.imshow(t, extent=(TX, TX + tw * TS, TY + th * TS, TY), interpolation='lanczos', zorder=1)
def tp(x, y): return TX + (x - cx0) * TS, TY + (y - 190) * TS   # v7 px -> page

# ---- axon
a = np.asarray(Image.open(AX))
ah, aw = a.shape[:2]
AS = 2900 / ah
AX0, AY0 = PW - 140 - aw * AS, 300
ax.imshow(a, extent=(AX0, AX0 + aw * AS, AY0 + ah * AS, AY0), interpolation='lanczos', zorder=2)
V = json.load(open(VIEW))
def apg(p): return AX0 + p[0] * AS, AY0 + p[1] * AS
S = V['S']; cosel = abs(V['U'][2])

# ---- construction lines: dashed verticals at the outer columns, behind the drawing so they read in the gaps
from scipy.spatial import ConvexHull
Rv, Uv = np.array(V['R']), np.array(V['U'])
def p3(x, y, z):
    P_ = np.array([x, y, z]); return apg((V['ox'] + (P_ @ Rv) * S, V['oy'] - (P_ @ Uv) * S))
C = np.array(V['columns'])
hull = C[ConvexHull(C).vertices]
ztop = 66 + V['OFF']['unit']
for (x, y) in hull:
    a_, b_ = p3(x, y, -4), p3(x, y, ztop)
    ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color='#8A9199', lw=0.6, ls=(0, (6, 4)), zorder=1.5)
# ---- people on the bridges (her white figures, grey outline)
P = pickle.load(open(PEOPLE, 'rb'))
names = ['woman walking', 'bearded man walking', 'couple walking with their dog', 'woman standing with a cup in her hands hero supporter k',
         'man from the back walking away', 'woman with beanie and bag is standing looking straight at you', 'guy with a hoodie standing up',
         'woman walking slowly casually dressed', 'handsome walking man from the side']
rng = np.random.default_rng(2)
PSC = 1.5
spots = V['people_spots'][:9]
pspot = None
for k, sp in enumerate(spots):
    nm = names[k % len(names)]; T = P[nm]
    fx, fy = apg(sp)
    flip = rng.random() < 0.5
    for it in T['items']:
        verts, codes = [], []
        for sub in it['sub']:
            for seg in sub:
                if seg[0] == 'M': verts.append(seg[1]); codes.append(Path.MOVETO)
                elif seg[0] == 'L': verts.append(seg[1]); codes.append(Path.LINETO)
                elif seg[0] == 'C': verts += list(seg[1:4]); codes += [Path.CURVE4] * 3
                elif seg[0] == 'Z': verts.append(verts[-1] if verts else (0, 0)); codes.append(Path.CLOSEPOLY)
        if not verts: continue
        vv = np.array(verts, float)
        if flip: vv[:, 0] *= -1
        px = fx + vv[:, 0] * S * AS * PSC
        py = fy - vv[:, 1] * S * AS * cosel * PSC
        pa = Path(np.c_[px, py], codes)
        ax.add_patch(PathPatch(pa, facecolor='white' if it['fill'] is not None else 'none',
                               edgecolor='#4A5058', lw=0.25, zorder=4))
    if k == 0: pspot = (fx, fy - 3 * S * AS * cosel)

# ---- biodiversity on the tree: birds + butterflies (pastel, simple)
BIRD = '#8FA2B3'
def perched(x, y, s, d=1):
    ax.add_patch(Ellipse((x, y), 1.6 * s, 0.95 * s, angle=-20 * d, fc=BIRD, ec='#5E6B77', lw=0.4, zorder=5))
    ax.add_patch(Circle((x + 0.7 * s * d, y - 0.45 * s), 0.34 * s, fc=BIRD, ec='#5E6B77', lw=0.4, zorder=5))
    ax.add_patch(Polygon([(x + 0.98 * s * d, y - 0.5 * s), (x + 1.3 * s * d, y - 0.42 * s), (x + 0.98 * s * d, y - 0.36 * s)],
                         fc='#D9B98A', ec='none', zorder=5))
    ax.add_patch(Polygon([(x - 0.65 * s * d, y + 0.1 * s), (x - 1.35 * s * d, y + 0.55 * s), (x - 1.2 * s * d, y + 0.15 * s)],
                         fc=BIRD, ec='#5E6B77', lw=0.4, zorder=5))
    ax.plot([x, x + 0.1 * s * d], [y + 0.45 * s, y + 0.8 * s], color='#5E6B77', lw=0.5, zorder=5)
def flying(x, y, s):
    vv = [(x - s, y - 0.2 * s), (x - 0.5 * s, y - 0.55 * s), (x, y), (x + 0.5 * s, y - 0.55 * s), (x + s, y - 0.2 * s)]
    ax.add_patch(PathPatch(Path(vv, [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3]),
                           fc='none', ec='#6F7E8C', lw=1.1, zorder=5, capstyle='round'))
def butterfly(x, y, s, c):
    for sx_ in (-1, 1):
        ax.add_patch(Ellipse((x + sx_ * 0.45 * s, y - 0.3 * s), 0.9 * s, 0.75 * s, angle=sx_ * 25, fc=c, ec='#7A6F78', lw=0.3, zorder=5))
        ax.add_patch(Ellipse((x + sx_ * 0.35 * s, y + 0.3 * s), 0.6 * s, 0.5 * s, angle=-sx_ * 25, fc=c, ec='#7A6F78', lw=0.3, zorder=5))
    ax.plot([x, x], [y - 0.4 * s, y + 0.45 * s], color='#6F6670', lw=0.6, zorder=5)

bird_xy = tp(1386, 1080)
perched(*bird_xy, 38, d=1)
perched(*tp(330, 900), 32, d=-1)
flying(*tp(1400, 380), 50); flying(*tp(1520, 470), 36); flying(*tp(330, 430), 40)
butterfly(*tp(560, 1330), 30, '#E8C7CE'); butterfly(*tp(1160, 1420), 24, '#C9D9E6')
butterfly(*tp(1480, 1250), 26, '#DCE6C9')

# ---- links
links = [  # (label tree, label building, tree px (v7), axon anchor)
    ('Leaves', 'Solar panels', tp(1170, 715), apg(V['anchors']['pv'])),
    ('Fruit', 'Units', tp(1287, 975), apg(V['anchors']['unit'])),
    ('Branches', 'Bridges', tp(1092, 1033), apg(V['anchors']['deck'])),
    ('Biodiversity', 'People', (bird_xy[0], bird_xy[1]), pspot),
    ('Trunk', 'Timber structure', tp(770, 1428), apg(V['anchors']['frame'])),
    ('Bark', 'Masonry walls', tp(770, 1645), apg(V['anchors']['ruin'])),
]
LC = '#6E767F'
GX0, GX1 = TX + tw * TS + 30, AX0 - 40   # label column = the gap
mx = (GX0 + GX1) / 2 + 60
ly = np.array([(p[1] + q[1]) / 2 for _, _, p, q in links])
for _ in range(200):   # spread label rows to >= 190 px apart, keep order
    for i in range(1, len(ly)):
        if ly[i] - ly[i - 1] < 190:
            dlt = (190 - (ly[i] - ly[i - 1])) / 2; ly[i - 1] -= dlt; ly[i] += dlt
HW = 330
for i, (l1, l2, p, q) in enumerate(links):
    y = ly[i]
    ax.plot([p[0], mx - HW, mx - HW], [p[1], y, y], color=LC, lw=0.8, ls=(0, (4, 3)), zorder=6)
    ax.plot([mx + HW, mx + HW, q[0]], [y, y, q[1]], color=LC, lw=0.8, ls=(0, (4, 3)), zorder=6)
    for pt in (p, q):
        ax.add_patch(Circle(pt, 11, fc='white', ec=LC, lw=0.9, zorder=7))
        ax.add_patch(Circle(pt, 4.5, fc=LC, ec='none', zorder=7))
    if LABELS:
        ax.text(mx, y, f'{l1.upper()}  =  {l2.upper()}', ha='center', va='center', fontsize=8, color='#4A5058',
                fontfamily=FN, zorder=8,
                bbox=dict(boxstyle='round,pad=0.5,rounding_size=0.8', fc=PAPER, ec='#C9CDD2', lw=0.6))
    else:
        ax.plot([mx - HW, mx + HW], [y, y], color=LC, lw=0.8, ls=(0, (4, 3)), zorder=6)

ax.text(140, 170, 'The Building as a Tree', fontsize=30, color='#4A5056', fontfamily=FN, va='top', zorder=9)
fig.savefig(STEM + '.png', dpi=DPI, facecolor=PAPER)
fig.savefig(STEM + '.pdf', dpi=DPI, facecolor=PAPER)
print('saved')
