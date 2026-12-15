# v79: full-height curtain wall on the east (grid C, y=30.55) face of both fire stair cores, overlaid on the v78 plan PNGs.
# usage: python3 glaze_plans.py SRC_DIR OUT_DIR   (reads Floor_N_Plan_v78.png, writes Floor_N_Plan_v79.png)
import sys
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
SRC,OUT=sys.argv[1],sys.argv[2]
X0,X1,Y0,Y1=783,966,-25,100                       # same frame as floor_plan_v78.py
K='#1F2328'; FROST='#C2D1DC'
IGU=1.75/12; PANE=0.157/12; MSL=1.875/12; MDP=6.0/12   # v78 window + mullion sizes
YO,YI=30.55,31.05                                  # core wall at grid C: outer / inner face (TW 0.5)
# glass runs between the inner faces of the two side walls (measured off the v78 PNGs)
SPANS=[(836.0,844.4),(906.6,914.9)]
NB=2                                               # 2 bays (~4.2 ft), centre mullion lines up with the stair well
def px(x): return 1112.5+(x-X0)*25
def py(y): return 4400-(682+(y-Y0)*25)
for f in range(1,6):
    im=np.array(Image.open(f'{SRC}/Floor_{f}_Plan_v78.png').convert('RGB'))
    for a,b in SPANS:                              # clear the solid wall between the jambs
        im[int(py(YI))-3:int(py(YO))+3, int(round(px(a)))+2:int(round(px(b)))-1]=255
    fig=plt.figure(figsize=(34,22),dpi=200); fig.figimage(im,0,0,zorder=0)
    _pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph]); ax.patch.set_alpha(0); ax.set_zorder(5)
    ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
    c=(YO+YI)/2
    for a,b in SPANS:
        # wall ends close at the jambs
        for x in (a,b): ax.plot([x,x],[YO,YI],color=K,lw=1.3,zorder=5,solid_capstyle='projecting')
        # glass: Frost Blue IGU drawn as 3 panes
        ax.add_patch(Rectangle((a,c-IGU/2),b-a,IGU,fc=FROST,ec='none',zorder=4))
        for o in (-IGU/2+PANE/2,0,IGU/2-PANE/2): ax.plot([a,b],[c+o,c+o],color=K,lw=0.3,zorder=4.1,solid_capstyle='butt')
        # mullions: at both jambs and between the bays (depth inward, into the core)
        for i in range(NB+1):
            x=a+(b-a)*i/NB; x=min(max(x,a+MSL/2),b-MSL/2)
            ax.add_patch(Rectangle((x-MSL/2,c-MDP/2),MSL,MDP,fc='white',ec=K,lw=0.6,zorder=4.2))
    fig.savefig(f'{OUT}/Floor_{f}_Plan_v79.png',dpi=200,facecolor='white'); plt.close(fig); print('ok',f)
