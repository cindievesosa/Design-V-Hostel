# F5 v93: in the four 8-bed corner units, run the short return wall at the bath-suite opening under the end of the
# partition so the two read as one L (same fix as 8Bed_Dorm_Plan_v4). Units are exact mirrors; patch found by template match.
# usage: python3 f5_8bed_wall.py Floor_5_Plan_v90.png Floor_5_Plan_v93.png
import sys, numpy as np
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('RGB'))
DK=np.array([31,35,40],np.uint8); WH=np.array([255,255,255],np.uint8)
H,W=35,55
for (r,c,fu,fl) in [(1105,1610,False,False),(1105,5185,False,True),(3144,1610,True,False),(3144,5185,True,True)]:
    p=a[r:r+H,c:c+W].copy()
    if fu: p=p[::-1]
    if fl: p=p[:,::-1]
    p[8:12,42:50]=DK; p[12:16,46:50]=DK          # top + end edge of the return carried over the partition
    p[12:16,12:46]=WH; p[16:20,42:46]=WH         # one continuous white core
    if fl: p=p[:,::-1]
    if fu: p=p[::-1]
    a[r:r+H,c:c+W]=p
Image.fromarray(a).save(sys.argv[2]); print('ok')
