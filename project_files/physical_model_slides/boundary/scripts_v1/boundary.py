# Boundary outline of the 1/8" model: outer perimeter of the ruin walls in plan, closed across the two
# courtyard openings by straight lines from wing to wing (along the wing end walls' outer faces).
# Model space = physical model mm (ft x 3.175, same as Frame_Joints_Units_1-8in_v2.3dm).
import json, sys, numpy as np, rhino3dm as r
sys.setrecursionlimit(100000)
from PIL import Image, ImageDraw
RES = 0.1  # mm per pixel
W = {w['n'].split()[0]: w for w in json.load(open('walls.json'))}
allV = np.vstack([np.array(w['v']).reshape(-1, 3) for w in W.values()])
x0, y0 = allV[:, 0].min() - 10, allV[:, 1].min() - 10
x1, y1 = allV[:, 0].max() + 10, allV[:, 1].max() + 10
Wpx, Hpx = int((x1 - x0) / RES) + 1, int((y1 - y0) / RES) + 1
toPx = lambda x, y: ((x - x0) / RES, (y1 - y) / RES)
img = Image.new('L', (Wpx, Hpx), 0); d = ImageDraw.Draw(img)
for w in W.values():  # plan projection of every wall triangle
    V = np.array(w['v']).reshape(-1, 3); F = np.array(w['f']).reshape(-1, 3)
    P = np.column_stack([(V[:, 0] - x0) / RES, (y1 - V[:, 1]) / RES])
    for t in F: d.polygon([tuple(P[t[0]]), tuple(P[t[1]]), tuple(P[t[2]])], fill=255)
# closing lines across the courtyards (wing to wing), along the wing end walls' outer faces at the courtyard end
def endface(k, xend, outer):
    V = np.array(W[k]['v']).reshape(-1, 3); e = V[np.abs(V[:, 0] - xend) < 3]
    return e[:, 1].min() if outer == 'min' else e[:, 1].max()
def bb(k): V = np.array(W[k]['v']).reshape(-1, 3); return V.min(0), V.max(0)
(a0, a1), (b0, b1) = bb('W10'), bb('W12'); (c0, c1), (e0, e1) = bb('W5'), bb('W6')
E = [(a1[0] - 4, endface('W10', a1[0], 'min')), (b0[0] + 4, endface('W12', b0[0], 'min'))]
Wc = [(c1[0] - 4, endface('W5', c1[0], 'max')), (e0[0] + 4, endface('W6', e0[0], 'max'))]
print('closures', np.round(E, 2).tolist(), np.round(Wc, 2).tolist())
for p, q in (E, Wc): d.line([toPx(*p), toPx(*q)], fill=255, width=5)
# seal hairline gaps between wall pieces (closing, 2.5 mm) before filling the inside
from PIL import ImageFilter
img = img.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.MinFilter(25)); d = ImageDraw.Draw(img)
ImageDraw.floodfill(img, (0, 0), 128)
M = (np.array(img) != 128)  # inside region (holes filled)
# morphological closing (0.5 mm) removes one-pixel pinches so the outline is one clean loop
Mi = Image.fromarray((M * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)); M = np.array(Mi) > 0
Image.fromarray((M * 255).astype('uint8')).resize((Wpx // 4, Hpx // 4)).save('/tmp/boundary_mask.png')
# outer contour: collect pixel edges between inside and outside, chain them into loops, keep the longest
H, Wd = M.shape; Mp = np.zeros((H + 2, Wd + 2), bool); Mp[1:-1, 1:-1] = M
nxt = {}
ys, xs = np.nonzero(Mp[:, 1:] != Mp[:, :-1])          # vertical edges between (x,y) and (x+1,y)
for y, x in zip(ys, xs):
    a, b = (x + 1, y), (x + 1, y + 1)                  # edge on grid line x+1 from y to y+1
    if Mp[y, x]: nxt[b] = nxt.get(b, []) + [a]          # inside on the left pixel: walk up
    else: nxt[a] = nxt.get(a, []) + [b]
ys, xs = np.nonzero(Mp[1:, :] != Mp[:-1, :])          # horizontal edges between (x,y) and (x,y+1)
for y, x in zip(ys, xs):
    a, b = (x, y + 1), (x + 1, y + 1)
    if Mp[y, x]: nxt[a] = nxt.get(a, []) + [b]
    else: nxt[b] = nxt.get(b, []) + [a]
loops = []
while nxt:
    k0 = next(iter(nxt)); loop = [k0]; k = k0
    while True:
        lst = nxt[k]; n = lst.pop()
        if not lst: del nxt[k]
        if n == k0: break
        loop.append(n); k = n
        if k not in nxt: break
    loops.append(loop)
pts = max(loops, key=len); print('loops', len(loops), 'outer edges', len(pts))
P = np.array(pts, float)
# Douglas-Peucker
def dp(pts, tol):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]; ab = b - a; n = np.hypot(*ab)
    dist = np.abs(ab[0]*(pts[:,1]-a[1]) - ab[1]*(pts[:,0]-a[0])) / n if n else np.hypot(*(pts - a).T)
    i = int(np.argmax(dist))
    if dist[i] > tol: return np.vstack([dp(pts[:i + 1], tol)[:-1], dp(pts[i:], tol)])
    return np.array([a, b])
# split the closed loop in two halves so DP has distinct end points
h = len(P) // 2
S = np.vstack([dp(P[:h + 1], 1.5)[:-1], dp(P[h:], 1.5)])
XY = np.column_stack([S[:, 0] - 1, S[:, 1] - 1]) * RES; XY = np.column_stack([XY[:, 0] + x0, y1 - XY[:, 1]])
if np.hypot(*(XY[0] - XY[-1])) > 1e-6: XY = np.vstack([XY, XY[:1]])
print('vertices', len(XY) - 1, 'extent', XY.min(0).round(2), XY.max(0).round(2))
m = r.File3dm(); m.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
L = r.Layer(); L.Name = 'MODEL BOUNDARY 1-8in (walls + courtyard closures)'; L.Color = (220, 60, 60, 255); li = m.Layers.Add(L)
pl = r.Polyline(); [pl.Add(float(x), float(y), 0.0) for x, y in XY]
at = r.ObjectAttributes(); at.LayerIndex = li; at.Name = 'Model boundary'
m.Objects.AddPolyline(pl, at)
out = sys.argv[1]; m.Write(out, 8); print('wrote', out)
np.save('/tmp/boundary_xy.npy', XY)
