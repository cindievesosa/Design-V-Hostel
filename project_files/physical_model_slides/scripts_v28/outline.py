# Heavy outline around the whole drawing's outer silhouette (holes ignored).
# usage: outline.py render.png mask.png out.png width_px
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
img, msk, out, wpx = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
COL = np.array([int(sys.argv[5][i:i+2], 16) for i in (0, 2, 4)]) if len(sys.argv) > 5 else np.array([26, 26, 26])
m = Image.open(msk).convert('L').point(lambda v: 0 if v < 128 else 255)   # 0 = object
ImageDraw.floodfill(m, (0, 0), 128)            # outside background -> 128
a = np.array(m)
solid = (a != 128)                             # object + enclosed holes
S = Image.fromarray((solid * 255).astype('uint8'))
k = wpx * 2 + 1
dil = np.array(S.filter(ImageFilter.MaxFilter(k if k % 2 else k + 1))) > 0
INSIDE = len(sys.argv) > 6 and sys.argv[6] == 'in'
if INSIDE:
    ero = np.array(S.filter(ImageFilter.MinFilter(k if k % 2 else k + 1))) > 0
    ring = solid & ~ero & (a == 0)
else:
    ring = dil & ~solid
base = np.array(Image.open(img).convert('RGB')).astype(float)
al = np.array(Image.fromarray((ring * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))).astype(float) / 255
al = np.maximum(al, ring * 1.0)[..., None]
base = base * (1 - al) + COL * al
Image.fromarray(base.astype('uint8')).save(out)
print('ring px', int(ring.sum()))
