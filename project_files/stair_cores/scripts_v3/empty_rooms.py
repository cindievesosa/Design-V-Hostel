# v81 (Cindi pin on F1 v80): empty the F1 rooms (furniture + fixtures out, bathrooms 104/105 kept) and put each room's name in its centre.
# usage: python3 empty_rooms.py Floor_1_Plan_v80.png Floor_1_Plan_v81.png
import sys, numpy as np
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf','/root/.fonts/montserrat-latin-700-normal.ttf'): fm.fontManager.addfont(f)
X0,X1,Y0,Y1=783,966,-25,100
def px(x): return 1112.5+(x-X0)*25
def py(y): return 4400-(682+(y-Y0)*25)
# 110 library keeps its stair. room boxes from f1_draw_v76.py ROOMBOX (+ library 110 in the NE corner)
ROOMS={'CAFE KITCHEN':(795.5,-11.45,825.5,7.05),'ADJACENT OFFICE':(845.6,30.0,855.2,39.5),'ADMIN SUITE':(890.5,30.55,905.5,50.55),
       'TRASH ROOM':(940.5,-11.45,955.5,9.55),'LIBRARY':(925.5,68.55,955.5,87.55)}
INSET=0.75
a=np.array(Image.open(sys.argv[1]).convert('RGB')); orig=a.copy()
for n,(x0,y0,x1,y1) in ROOMS.items():
    I=0.35 if n in ('LIBRARY','ADJACENT OFFICE') else INSET          # library booths sit tight to its glass walls
    sub=a[int(py(y1-I)):int(py(y0+I)), int(px(x0+I)):int(px(x1-I))]
    sub[sub.mean(axis=2)>60]=255
_o=a[2094:2120,2872:2912]; _o[_o.mean(axis=2)>60]=255   # 106: shelf corner tight under the north wall
a[3083:3178,1983:2062]=255                                   # 103: walk-in cooler door (cooler itself is light linework, already out)
a[1055:1373,4682:4842]=orig[1055:1373,4682:4842]             # 110: keep the stair up to the library mezzanine (210)
for r0,r1,c0,c1 in ((2078,2178,2742,2848),(2916,3024,1888,1988),(1912,1996,3808,3892),(3044,3136,5054,5158),(1308,1382,5118,5257)):
    a[r0:r1,c0:c1]=np.minimum(a[r0:r1,c0:c1],np.where(orig[r0:r1,c0:c1].mean(axis=2,keepdims=True)<200,orig[r0:r1,c0:c1],255))  # entry door swings
fig=plt.figure(figsize=(34,22),dpi=200); fig.figimage(a,0,0,zorder=0)
_pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph]); ax.patch.set_alpha(0); ax.set_zorder(5)
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
for n,(x0,y0,x1,y1) in ROOMS.items():
    nar=x1-x0<16; t=n.replace(' ','\n') if nar else n
    ax.text((x0+x1)/2,(y0+y1)/2,t,ha='center',va='center',fontsize=(10.5 if x1-x0<11 else 12) if nar else 15,family='Montserrat',weight='medium',color='#1F2328',linespacing=1.3)
fig.canvas.draw(); out=np.asarray(fig.canvas.buffer_rgba())[:,:,:3]
Image.fromarray(out).save(sys.argv[2]); print('ok')
