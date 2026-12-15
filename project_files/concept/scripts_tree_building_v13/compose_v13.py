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
AXKIND = AX.replace('.png', '_kind.npy')
import os
LABELS = os.environ.get('LABELS', '1') == '1'
ICONS = os.environ.get('ICONS', '0') == '1'; ICONDIR = os.environ.get('ICONDIR', '/home/user/icons/')
ICONKEY = {'Leaves': 'leaves', 'Fruit': 'fruit', 'Branches': 'branches', 'Biodiversity': 'bird', 'Trunk': 'trunk', 'Bark': 'roots'}
fm.fontManager.addfont(FONT); FN = fm.FontProperties(fname=FONT).get_name()
PW, PH, DPI = 5100, 3300, 300
PAPER = (1.0, 1.0, 1.0)   # v4: white background
fig = plt.figure(figsize=(PW / DPI, PH / DPI), dpi=DPI)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(PH, 0); ax.axis('off'); ax.set_autoscale_on(False)
fig.patch.set_facecolor(PAPER)

# ---- tree (v7 without its title, trimmed to content)
t = np.asarray(Image.open(TREE).convert('RGB'))[190:]
cx0, cx1 = 150, 1560
t = t[:, cx0:cx1]
t = np.clip(t.astype(np.float32) / np.array([246, 245, 241], np.float32), 0, 1)   # paper -> white
th, tw = t.shape[:2]
TS = 2880 / th
TY = 360
_a = Image.open(AX); _AS = 2900 / _a.size[1]
TX = (PW - (tw * TS + float(os.environ.get('GAP', 650)) + _a.size[0] * _AS)) / 2
ax.imshow(t, extent=(TX, TX + tw * TS, TY + th * TS, TY), interpolation='lanczos', zorder=1)
def tp(x, y): return TX + (x - cx0) * TS, TY + (y - 190) * TS   # v7 px -> page

# ---- axon
a = np.asarray(Image.open(AX))
ah, aw = a.shape[:2]
AS = 2900 / ah
GAP = float(os.environ.get('GAP', 650))
AX0, AY0 = TX + tw * TS + GAP, 300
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
ztop = 66 + V['OFF'].get('u5', V['OFF']['unit'])
for (x, y) in hull:
    a_, b_ = p3(x, y, V['OFF']['frame']), p3(x, y, ztop)   # v12: dashed only above the frame; solid ties below
    ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color='#8A9199', lw=0.6, ls=(0, (6, 4)), zorder=1.5)
# v11: tie every post to the column it carries (thin solid line from post top up to the column base)
if 'found' in V['OFF']:
    for (x, y) in C:
        a_, b_ = p3(x, y, V['OFF']['found']), p3(x, y, V['OFF']['frame'])
        ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color='#7F868D', lw=0.55, zorder=1.6)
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
    cand_p = (fx, fy - 3 * S * AS * cosel)
    dA = apg(V['anchors']['deck'])
    if pspot is None or (abs(cand_p[0] - dA[0]) + abs(cand_p[1] - dA[1]) > 250 and abs(cand_p[0] - AX0) < abs(pspot[0] - AX0)) or (abs(pspot[0] - dA[0]) + abs(pspot[1] - dA[1]) <= 250): pspot = cand_p

# ---- biodiversity on the tree: birds + butterflies (pastel, simple)
BIRD = '#4F8DC4'   # v10: more vibrant bird
def perched(x, y, s, d=1):
    ax.add_patch(Ellipse((x, y), 1.6 * s, 0.95 * s, angle=-20 * d, fc=BIRD, ec='#5E6B77', lw=0.4, zorder=5))
    ax.add_patch(Circle((x + 0.7 * s * d, y - 0.45 * s), 0.34 * s, fc=BIRD, ec='#5E6B77', lw=0.4, zorder=5))
    ax.add_patch(Polygon([(x + 0.98 * s * d, y - 0.5 * s), (x + 1.3 * s * d, y - 0.42 * s), (x + 0.98 * s * d, y - 0.36 * s)],
                         fc='#F2A23A', ec='none', zorder=5))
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

bird_xy = tp(1019, 1150)
# v4: bird sits level with the person it links to (orthogonal link)
_sp = [apg(s_) for s_ in V['people_spots'][:9]]
_sp = [(x_, y_ - 3 * S * AS * cosel * PSC) for x_, y_ in _sp]
pspot = min(_sp, key=lambda q_: abs(q_[1] - bird_xy[1]))
bird_xy = (bird_xy[0], pspot[1])
perched(*bird_xy, 38, d=1)
perched(*tp(330, 900), 32, d=-1)
flying(*tp(1400, 380), 50); flying(*tp(1520, 470), 36); flying(*tp(330, 430), 40)
butterfly(*tp(560, 1330), 30, '#E8C7CE'); butterfly(*tp(1160, 1420), 24, '#C9D9E6')
butterfly(*tp(1480, 1250), 26, '#DCE6C9')

# ---- links
# ---- v4 orthogonal links: each line is horizontal; tree end on the matching part, building end on the matching layer
km = np.load(AXKIND)
tf = t
r_, g_, b_ = tf[..., 0], tf[..., 1], tf[..., 2]
mx_ = tf.max(2); mn_ = tf.min(2)
FRUIT = (r_ - g_ > 0.12) & (r_ > 0.7)
LEAF = (g_ - r_ > 0.03) & (g_ - b_ > 0.05) & (mx_ < 0.92)
WOOD = ((mx_ - mn_) < 0.06) & (mx_ < 0.72)
def trow(y):  # page y -> tree image row
    return int(round((y - TY) / TS))
def arow(y): return int(round((y - AY0) / AS))
def tree_x(mask, y, near=None):
    r = trow(y)
    if r < 0 or r >= mask.shape[0]: return None
    cols = np.nonzero(mask[r])[0]
    if near is not None: cols = cols[np.abs(cols - near) < 45]
    if len(cols) == 0: return None
    return TX + cols.max() * TS
def ax_x(kc, y):
    r = arow(y)
    if r < 0 or r >= km.shape[0]: return None
    nz = np.nonzero(km[r] > 0)[0]
    if kc not in (1, 2):
        cols = np.nonzero(km[r] == kc)[0]
        return None if len(cols) == 0 else AX0 + cols.min() * AS
    if len(nz) == 0 or km[r, nz.min()] != kc: return None   # v13: the first thing the link meets must be its own layer
    return AX0 + nz.min() * AS
trunk_col = int(np.median(np.nonzero(WOOD[trow(TY + 0.80 * th * TS) - 200])[0]))
SPEC = [('leaves', LEAF, 5, None), ('fruit', FRUIT, 4, None), ('branches', WOOD, 3, None),
        ('bird', None, None, None), ('trunk', WOOD, 2, trunk_col), ('bark', WOOD, 1, trunk_col), ('roots', WOOD, 6, None)]
ys_all = np.arange(int(TY), int(TY + th * TS), 4)
links = []
prev = -1e9
for key, mask, kc, near in SPEC:
    if key == 'bird':
        y = bird_xy[1]; links.append((key, (bird_xy[0], y), (pspot[0], y))); prev = y; continue
    ok = [y for y in ys_all if y > prev + 220 and tree_x(mask, y, near) is not None and ax_x(kc, y) is not None]
    if key == 'branches': ok = [y for y in ok if y < bird_xy[1] - 220 and trow(y) < trow(TY + 0.62 * th * TS)]
    if key == 'leaves': ok = [y for y in ok if trow(y) < 0.35 * th]
    if key == 'fruit': ok = [y for y in ok if y < bird_xy[1] - 300]
    if key == 'trunk': ok = [y for y in ok if y > bird_xy[1] + 220]
    if key == 'trunk': ok = [y for y in ok if 0.60 * th < trow(y) < 0.72 * th]
    if key == 'bark': ok = [y for y in ok if 0.70 * th < trow(y) < 0.80 * th]
    if key == 'roots': ok = [y for y in ok if trow(y) > trow(TY + 0.80 * th * TS)]
    if key == 'roots':   # v13: footings sit under the columns now, above the ruin: run along the root zone, then turn up to the corner footing
        ok = [y for y in ys_all if y > prev + 220 and trow(y) > trow(TY + 0.80 * th * TS) and tree_x(mask, y, near) is not None]
        y = ok[len(ok) // 3]
        fr = np.nonzero((km == 6).any(1))[0]; best = None
        for r in fr:
            nz = np.nonzero(km[r] > 0)[0]
            if km[r, nz.min()] == 6 and (best is None or nz.min() < best[1]): best = (r, nz.min())
        fx, fy = AX0 + best[1] * AS, AY0 + best[0] * AS
        links.append((key, (tree_x(mask, y, near), y), (fx, y), (fx, fy))); prev = y; continue
    if not ok: print('no row for', key); continue
    y = ok[0] if key in ('trunk', 'bark') else ok[len(ok) // 2] if key not in ('branches', 'fruit') else ok[-1] if key == 'branches' else ok[len(ok) // 3]
    links.append((key, (tree_x(mask, y, near), y), (ax_x(kc, y), y))); prev = y
LC = '#6E767F'
IX = (TX + tw * TS + AX0) / 2
for key, p, q, *e in links:
    pts = [p, q] + e
    ax.plot([a[0] for a in pts], [a[1] for a in pts], color=LC, lw=0.56, ls=(0, (12, 9)), zorder=6)
    for pt in (p, pts[-1]):
        ax.add_patch(Circle(pt, 11, fc='white', ec=LC, lw=0.9, zorder=7))
        ax.add_patch(Circle(pt, 4.5, fc=LC, ec='none', zorder=7))
    if ICONS:
        ax.add_patch(Circle((IX, p[1]), 78, fc='white', ec='black', lw=1.4, zorder=8))
        ic = np.asarray(Image.open(ICONDIR + f'icon_{key}.png').convert('RGBA'))
        rr = 48
        ax.imshow(ic, extent=(IX - rr, IX + rr, p[1] + rr, p[1] - rr), zorder=9, interpolation='lanczos')
print([(l[0], int(l[1][1])) for l in links])

ax.text(140, 170, 'The Building as a Tree', fontsize=30, color='#4A5056', fontfamily=FN, va='top', zorder=9)
fig.savefig(STEM + '.png', dpi=DPI, facecolor=PAPER)
fig.savefig(STEM + '.pdf', dpi=DPI, facecolor=PAPER)
print('saved')
