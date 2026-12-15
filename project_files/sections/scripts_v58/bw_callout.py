# v1 B/W callout from node.js passes (id / lines / arrows).
# Cindi: fully black + white; assembled on top, exploded below; silhouette of every object 1.5x its inside lines;
# bolts (steel) and plates really thin.
import json, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
D = '/tmp/ps/cn/'
W_IN = {'timber': 3.0, 'plate': 1.2, 'steel': 1.2}      # inside-line widths, px at 2400 px canvas
SIL = 1.5                                               # silhouette = 1.5 x inside line
ARROW = 1.8
COLOR = '--color' in sys.argv or '--white' in sys.argv
WHITE = '--white' in sys.argv
TAG = 'white_v4' if WHITE else 'color_v3' if COLOR else 'bw_v1'   # v3: exploded 50% closer, same piece scale as v2

def ink(mask, w):
    """coverage of a line of width w around marked pixels (mask)."""
    if not mask.any(): return np.zeros(mask.shape)
    d = nd.distance_transform_edt(~mask)
    return np.clip(w / 2 + 0.5 - d, 0, 1)

def view(mode):
    a = np.array(Image.open(D + f'{mode}_id.png').convert('RGB')).astype(np.int64)
    ids = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    ids[ids == 0xFFFFFF] = 0
    kinds = ['bg'] + json.load(open(D + f'{mode}_id.png.json'))
    ids[ids >= len(kinds)] = 0
    K = np.array([{'bg': 0, 'timber': 1, 'plate': 2, 'steel': 3}[k] for k in kinds])[ids]
    # id boundaries (both sides marked); thin if either side is steel/plate
    bd = np.zeros(ids.shape, bool); thin = np.zeros(ids.shape, bool)
    for dy, dx in ((0, 1), (1, 0)):
        A = ids[:ids.shape[0] - dy, :ids.shape[1] - dx]; B = ids[dy:, dx:]
        ka = K[:K.shape[0] - dy, :K.shape[1] - dx]; kb = K[dy:, dx:]
        e = A != B; t = e & ((ka >= 2) | (kb >= 2))
        for (sy, sx) in ((slice(0, ids.shape[0] - dy), slice(0, ids.shape[1] - dx)), (slice(dy, None), slice(dx, None))):
            bd[sy, sx] |= e; thin[sy, sx] |= t
    out = np.maximum(ink(bd & ~thin, W_IN['timber'] * SIL) - 0.0, 0)
    # silhouettes are drawn centred on the boundary pair -> ink() on both-side marks: shift by half a px
    out = np.maximum(ink(bd & ~thin, W_IN['timber'] * SIL - 1), ink(bd & thin, max(W_IN['plate'] * SIL - 1, 0.6)))
    # inside lines: dark pixels of the lines pass that are not on a silhouette
    L = np.array(Image.open(D + f'{mode}_lines.png').convert('L')) < 128
    near = nd.binary_dilation(bd, iterations=2)
    inner = L & ~near
    out = np.maximum(out, ink(inner & (K == 1), W_IN['timber']))
    out = np.maximum(out, ink(inner & (K >= 2), W_IN['plate']))
    try:
        Ar = np.array(Image.open(D + f'{mode}_arrows.png').convert('L')) < 128
        out = np.maximum(out, ink(Ar, ARROW))
    except FileNotFoundError: pass
    if COLOR:   # v2 (Cindi 08:39): colour, original wood grain + shadows, same linework on top
        col = np.array(Image.open(D + f'{mode}_{"white" if WHITE else "color"}.png').convert('RGB')).astype(float)
        if WHITE:   # lift the lit faces to paper white, shadows + grain keep their tone
            obj = ids > 0; col = np.clip(col * 255.0 / np.percentile(col[obj].mean(1), 97), 0, 255)
        img = (col * (1 - out[..., None])).astype(np.uint8)
    else:
        img = (255 * (1 - out)).astype(np.uint8)
    ys, xs = np.where((out > 0.05) | (ids > 0))
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

if __name__ == '__main__':
    A, E = view('assembled'), view('exploded')
    import os; os.makedirs('/tmp/ps/w/v38/callout', exist_ok=True)
    Image.fromarray(A).save(f'/tmp/ps/w/v38/callout/assembled_{TAG}.png'); Image.fromarray(E).save(f'/tmp/ps/w/v38/callout/exploded_{TAG}.png')
    gap = 915 if COLOR else 160; pad = 60   # v3: same gap as the section callout (v57)
    Wd = max(A.shape[1], E.shape[1]) + 2 * pad
    H = A.shape[0] + E.shape[0] + gap + 2 * pad
    C = np.full((H, Wd) + A.shape[2:], 255, np.uint8)
    C[pad:pad + A.shape[0], (Wd - A.shape[1]) // 2:(Wd - A.shape[1]) // 2 + A.shape[1]] = A
    y = pad + A.shape[0] + gap
    C[y:y + E.shape[0], (Wd - E.shape[1]) // 2:(Wd - E.shape[1]) // 2 + E.shape[1]] = E
    out = D + f'callout_{TAG}.png'
    Image.fromarray(C).save(out); print(out, C.shape)
