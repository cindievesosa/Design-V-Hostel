# v90 (Cindi on F5 v82): connect the two F5 bridge stubs north of the stair cores with a 5 ft bridge (grid 3 to 6, y 52.7-57.6).
# usage: python3 f5_bridge.py Floor_5_Plan_v82.png Floor_5_Plan_v90.png
import sys, numpy as np
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('RGB')); o=a.copy()
R0,R1=1652,1777            # deck rows of the existing stubs (5 ft)
C0,C1=2678,4187            # west stub end rail .. east stub end rail (both removed: the deck is now continuous)
P=14                       # board spacing in px (0.55 ft)
tile=o[R0:R1,2500:2500+P]
for c in range(C0,C1): a[R0:R1,c]=tile[:,(c-2500)%P]
EDGE=(195,179,153); RA=(96,97,100); RB=(122,121,118); RF=(221,209,191)
for top in (True,False):
    e=R0 if top else R1-1; s=1 if top else -1
    a[e,C0:C1]=EDGE
    a[e+s*10,C0:C1]=RA; a[e+s*11,C0:C1]=RF; a[e+s*12,C0:C1]=RF; a[e+s*13,C0:C1]=RF; a[e+s*14,C0:C1]=RB   # rail line 4 in from the open edge
# only the open sides get edge + rail: restore where the stubs meet the unit (west) / core (east) walls
a[R0:R1,:2700]=np.where(np.arange(2700)[None,:,None]<C0,a[R0:R1,:2700],a[R0:R1,:2700])
Image.fromarray(a).save(sys.argv[2]); print('ok')
