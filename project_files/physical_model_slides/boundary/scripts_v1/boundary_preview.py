import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
XY = np.load('/tmp/boundary_xy.npy'); S = 6.0  # px per mm
W = json.load(open('walls.json')); G = json.load(open('geom.json'))
x0, y0, x1, y1 = -300, -70, 285, 320
im = Image.new('RGB', (int((x1 - x0) * S), int((y1 - y0) * S)), 'white'); d = ImageDraw.Draw(im)
T = lambda x, y: ((x - x0) * S, (y1 - y) * S)
for w in W:
    V = np.array(w['v']).reshape(-1, 3); F = np.array(w['f']).reshape(-1, 3)
    for t in F[::1]: d.polygon([T(*V[i][:2]) for i in t], fill=(210, 212, 216))
for s0 in G['sticks']:
    if s0[5] - s0[2] > 10: continue
    d.rectangle([T(s0[0], s0[4]), T(s0[3], s0[1])], fill=(210, 169, 112))
d.line([T(x, y) for x, y in XY], fill=(214, 48, 49), width=7)
for x, y in XY[:-1]: d.ellipse([T(x, y)[0] - 6, T(x, y)[1] - 6, T(x, y)[0] + 6, T(x, y)[1] + 6], fill=(214, 48, 49))
im.save(sys.argv[1]); print(im.size)
