# v90 (Cindi pin on F2 v82): empty the F2 rooms (furniture out; bathrooms 205/206 + locker-room showers kept), name in each room's centre.
# usage: python3 empty_rooms_f2.py Floor_2_Plan_v82.png Floor_2_Plan_v90.png
import sys, numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf',): fm.fontManager.addfont(f)
X0,X1,Y0,Y1=783,966,-25,100
def px(x): return 1112.5+(x-X0)*25
def py(y): return 4400-(682+(y-Y0)*25)
# room boxes from repo f2_rooms_draw_v71.py ROOMBOX; library = work study lounge 210 (F to D, grid 7-8)
ROOMS={'GUEST KITCHEN':(795.5,-11.45,825.5,9.55),'FITNESS CENTER':(805.5,68.55,825.5,87.55),'JANITOR':(795.5,60.55,801.5,68.55),
       'STORAGE':(890.5,30.55,905.5,45.55),'LAUNDRY ROOM':(935.04,9.55,955.5,30.55),'HOUSEKEEPING':(925.5,-11.45,955.5,9.55),
       'LIBRARY':(925.5,49.55,955.5,87.55)}
LABEL={'LIBRARY':(940.5,58.6),'LAUNDRY ROOM':(946.6,20.05),'JANITOR':(798.5,66.6)}   # below the open-to-below void
a=np.array(Image.open(sys.argv[1]).convert('RGB')); orig=a.copy()
dark=binary_dilation(orig.mean(axis=2)<90,iterations=3)          # walls, doors, swings stay
for n,(x0,y0,x1,y1) in ROOMS.items():
    I=0.35 if n in ('LIBRARY','JANITOR') else 0.6
    r0,r1,c0,c1=int(py(y1-I)),int(py(y0+I)),int(px(x0+I)),int(px(x1-I))
    sub=a[r0:r1,c0:c1]; m=(sub.mean(axis=2)>60)&~dark[r0:r1,c0:c1]; sub[m]=255
a[1050:1410,4683:5282]=orig[1050:1410,4683:5282]                  # library: keep stair + open-to-below void + its edge
fig=plt.figure(figsize=(34,22),dpi=200); fig.figimage(a,0,0,zorder=0)
_pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph]); ax.patch.set_alpha(0); ax.set_zorder(5)
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
for n,(x0,y0,x1,y1) in ROOMS.items():
    cx,cy=LABEL.get(n,((x0+x1)/2,(y0+y1)/2)); w=x1-x0
    nar=w<16; t=n.replace(' ','\n') if nar else n
    fs=8 if w<7 else ((10.5 if w<11 else 12) if nar else 15)
    ax.text(cx,cy,t,ha='center',va='center',fontsize=fs,family='Montserrat Medium',color='#1F2328',linespacing=1.3)
fig.canvas.draw(); out=np.asarray(fig.canvas.buffer_rgba())[:,:,:3]
Image.fromarray(out).save(sys.argv[2]); print('ok')
