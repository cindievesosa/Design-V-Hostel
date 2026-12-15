# v98 (Cindi 10:27): her hand-drawn ring placed over every tree opening in the bridges, light + low opacity.
# usage: python3 tree_rings.py base_plan.png render_or_none floor_level out.png
#   base_plan = the plan WITHOUT the shadow backdrop (used to test whether the trunk sits in a bridge deck)
#   render    = plan with backdrop to draw on (same frame); level in ft (0,12,24,36,48)
import sys, pickle, numpy as np
from PIL import Image
base=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
out=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
lev=int(sys.argv[3])
def px(x): return 1112.5+(x-783)*25
def py(y): return 4400-(682+(y+25)*25)
cuts=pickle.load(open('/tmp/gw/tc.pkl','rb'))[lev]
ring=np.asarray(Image.open('/tmp/gw/v98/tree_ring.png').convert('L')).astype(float)
DIA=4.8*25                                  # ring art ~4.8 ft across: its inner edge sits just outside the ~3.4 ft opening
from PIL import Image as I
r=np.asarray(I.fromarray(ring.astype(np.uint8)).resize((int(DIA),int(DIA*ring.shape[0]/ring.shape[1])),I.LANCZOS)).astype(float)
A=np.clip((245-r)/200,0,1)*0.45             # low opacity
COL=np.array([0x8B,0x90,0x97],float)
DECK=np.array([0xEE,0xE8,0xDF])
seen=[]
for n,x,y,rad in cuts:
    if not (n.startswith('Tree') or n.startswith('Court')): continue
    if any(abs(x-a)<1 and abs(y-b)<1 for a,b in seen): continue
    cx,cy=px(x),py(y)
    ang=np.linspace(0,2*np.pi,48,endpoint=False)
    pts=[base[int(cy+2.6*25*np.sin(t)),int(cx+2.6*25*np.cos(t))] for t in ang]
    deck=np.mean([np.abs(p-DECK).max()<14 for p in pts])
    if deck<0.5: continue                    # trunk not inside a bridge deck: no opening there
    seen.append((x,y))
    h,w=A.shape; r0=int(cy-h/2); c0=int(cx-w/2)
    sub=out[r0:r0+h,c0:c0+w]; a=A[...,None]
    out[r0:r0+h,c0:c0+w]=sub*(1-a)+COL*a
    print('ring',n,round(x,1),round(y,1),'deck',round(deck,2))
Image.fromarray(out.round().astype(np.uint8)).save(sys.argv[4]); print('ok')
