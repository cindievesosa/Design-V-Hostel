# Lay a shadow render (4575x3125, 25 px/ft, plan x 783-966, y -25..100) under a plan PNG (6800x4400) by multiply.
# usage: python3 shadow_backdrop.py plan.png render.png out.png [strength 0-1]
import sys, numpy as np
from PIL import Image
p=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255
r=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)/255
k=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
r=1-(1-r)*k
bg=np.ones_like(p); bg[593:593+3125,1112:1112+4575]=r
Image.fromarray((p*bg*255+0.5).astype(np.uint8)).save(sys.argv[3]); print('ok')
